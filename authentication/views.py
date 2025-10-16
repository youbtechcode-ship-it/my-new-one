"""
Views for authentication app
"""

from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import UserSession
from .serializers import (
    UserRegistrationSerializer, UserLoginSerializer, UserSerializer,
    ChangePasswordSerializer, UserSessionSerializer
)

User = get_user_model()


class CustomTokenObtainPairView(TokenObtainPairView):
    """Custom JWT token view with additional user data"""
    
    def post(self, request, *args, **kwargs):
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Update last activity and login IP
            user.last_activity = timezone.now()
            user.last_login_ip = self.get_client_ip(request)
            user.save()
            
            # Create or update user session
            self.create_user_session(user, request)
            
            # Generate tokens
            refresh = RefreshToken.for_user(user)
            access = refresh.access_token
            
            # Add XP for daily login
            from xp_system.models import XPLog
            XPLog.add_xp(
                user=user,
                action='daily_login',
                xp_amount=10,
                description='Daily login bonus'
            )
            
            return Response({
                'access': str(access),
                'refresh': str(refresh),
                'user': UserSerializer(user).data
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def create_user_session(self, user, request):
        """Create or update user session"""
        device_info = {
            'browser': request.META.get('HTTP_USER_AGENT', 'Unknown'),
            'platform': request.META.get('HTTP_SEC_CH_UA_PLATFORM', 'Unknown'),
        }
        
        ip_address = self.get_client_ip(request)
        
        # Check if user has reached device limit
        active_sessions = UserSession.objects.filter(user=user, is_active=True).count()
        if active_sessions >= user.max_devices:
            # Deactivate oldest session
            oldest_session = UserSession.objects.filter(
                user=user, is_active=True
            ).order_by('created_at').first()
            if oldest_session:
                oldest_session.is_active = False
                oldest_session.save()
        
        # Create new session
        UserSession.objects.create(
            user=user,
            device_info=device_info,
            ip_address=ip_address
        )


class UserRegistrationView(generics.CreateAPIView):
    """User registration view"""
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            # Generate tokens for immediate login
            refresh = RefreshToken.for_user(user)
            access = refresh.access_token
            
            return Response({
                'access': str(access),
                'refresh': str(refresh),
                'user': UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(generics.RetrieveUpdateAPIView):
    """User profile view"""
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user


class ChangePasswordView(generics.GenericAPIView):
    """Change password view"""
    serializer_class = ChangePasswordSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user = request.user
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            
            # Logout all other sessions
            UserSession.objects.filter(user=user).exclude(
                device_info__browser=request.META.get('HTTP_USER_AGENT', 'Unknown')
            ).update(is_active=False)
            
            return Response({'message': 'Password changed successfully'})
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserSessionsView(generics.ListAPIView):
    """User sessions management view"""
    serializer_class = UserSessionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return UserSession.objects.filter(user=self.request.user, is_active=True)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def logout_session(request, session_id):
    """Logout specific session"""
    try:
        session = UserSession.objects.get(id=session_id, user=request.user)
        session.is_active = False
        session.save()
        return Response({'message': 'Session logged out successfully'})
    except UserSession.DoesNotExist:
        return Response({'error': 'Session not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def logout_all_sessions(request):
    """Logout all sessions except current"""
    current_browser = request.META.get('HTTP_USER_AGENT', 'Unknown')
    UserSession.objects.filter(user=request.user).exclude(
        device_info__browser=current_browser
    ).update(is_active=False)
    
    return Response({'message': 'All other sessions logged out successfully'})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_stats(request):
    """Get user statistics"""
    user = request.user
    
    # Get user's post count
    posts_count = user.posts.count()
    
    # Get user's followers and following count
    followers_count = user.followers.count()
    following_count = user.following.count()
    
    # Get user's total likes received
    total_likes = sum(post.likes_count for post in user.posts.all())
    
    # Get user's total comments received
    total_comments = sum(post.comments_count for post in user.posts.all())
    
    return Response({
        'posts_count': posts_count,
        'followers_count': followers_count,
        'following_count': following_count,
        'total_likes_received': total_likes,
        'total_comments_received': total_comments,
        'xp': user.xp,
        'level': user.level,
    })
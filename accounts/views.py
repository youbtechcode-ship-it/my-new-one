from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator
from django.contrib.auth import get_user_model
from django.db.models import Q
from .models import Profile, UserSettings, Follow, XPLog, Analytics, UserDevice
from .serializers import (
    UserRegistrationSerializer, UserLoginSerializer, UserSerializer,
    ProfileSerializer, UserSettingsSerializer, FollowSerializer,
    XPLogSerializer, AnalyticsSerializer, PasswordChangeSerializer
)
from .authentication import generate_tokens, verify_refresh_token
from .xp_system import award_xp, get_leaderboard, get_weekly_xp_data

User = get_user_model()


@method_decorator(ratelimit(key='ip', rate='5/m', method='POST'), name='post')
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate tokens
        access_token, refresh_token = generate_tokens(user)
        
        # Create device record
        device_id = request.data.get('device_id', 'web')
        device_name = request.data.get('device_name', 'Web Browser')
        UserDevice.objects.create(
            user=user,
            device_id=device_id,
            device_name=device_name
        )
        
        # Award daily login XP
        award_xp(user, 'daily_login')
        
        response = Response({
            'message': 'Registration successful',
            'user': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)
        
        # Set HTTP-only cookie
        response.set_cookie(
            'access_token',
            access_token,
            max_age=60 * 60 * 24 * 10,  # 10 days
            httponly=True,
            secure=False,  # Set to True in production
            samesite='Lax'
        )
        
        response.set_cookie(
            'refresh_token',
            refresh_token,
            max_age=60 * 60 * 24 * 30,  # 30 days
            httponly=True,
            secure=False,
            samesite='Lax'
        )
        
        return response


@method_decorator(ratelimit(key='ip', rate='10/m', method='POST'), name='post')
class LoginView(generics.GenericAPIView):
    serializer_class = UserLoginSerializer
    permission_classes = [AllowAny]
    
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.validated_data['user']
        
        # Generate tokens
        access_token, refresh_token = generate_tokens(user)
        
        # Update or create device record
        device_id = request.data.get('device_id', 'web')
        device_name = request.data.get('device_name', 'Web Browser')
        device, created = UserDevice.objects.get_or_create(
            user=user,
            device_id=device_id,
            defaults={'device_name': device_name, 'is_active': True}
        )
        if not created:
            device.is_active = True
            device.save()
        
        # Award daily login XP
        award_xp(user, 'daily_login')
        
        response = Response({
            'message': 'Login successful',
            'user': UserSerializer(user).data
        })
        
        # Set HTTP-only cookies
        response.set_cookie(
            'access_token',
            access_token,
            max_age=60 * 60 * 24 * 10,
            httponly=True,
            secure=False,
            samesite='Lax'
        )
        
        response.set_cookie(
            'refresh_token',
            refresh_token,
            max_age=60 * 60 * 24 * 30,
            httponly=True,
            secure=False,
            samesite='Lax'
        )
        
        return response


class LogoutView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        # Deactivate current device
        device_id = request.data.get('device_id', 'web')
        try:
            device = UserDevice.objects.get(user=request.user, device_id=device_id)
            device.is_active = False
            device.save()
        except UserDevice.DoesNotExist:
            pass
        
        response = Response({'message': 'Logout successful'})
        response.delete_cookie('access_token')
        response.delete_cookie('refresh_token')
        
        return response


class LogoutAllDevicesView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        # Deactivate all user devices
        UserDevice.objects.filter(user=request.user).update(is_active=False)
        
        response = Response({'message': 'Logged out from all devices'})
        response.delete_cookie('access_token')
        response.delete_cookie('refresh_token')
        
        return response


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        return self.request.user.profile


class UserProfileView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        username = self.kwargs.get('username')
        return User.objects.get(username=username)


class UserSettingsView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSettingsSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        return self.request.user.settings


class FollowUserView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, username):
        try:
            user_to_follow = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        if user_to_follow == request.user:
            return Response({'error': 'Cannot follow yourself'}, status=status.HTTP_400_BAD_REQUEST)
        
        follow, created = Follow.objects.get_or_create(
            follower=request.user,
            followed=user_to_follow
        )
        
        if created:
            # Award XP to followed user
            award_xp(user_to_follow, 'gain_follower')
            
            return Response({'message': 'User followed successfully'})
        else:
            return Response({'error': 'Already following this user'}, status=status.HTTP_400_BAD_REQUEST)


class UnfollowUserView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, username):
        try:
            user_to_unfollow = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        try:
            follow = Follow.objects.get(follower=request.user, followed=user_to_unfollow)
            follow.delete()
            return Response({'message': 'User unfollowed successfully'})
        except Follow.DoesNotExist:
            return Response({'error': 'Not following this user'}, status=status.HTTP_400_BAD_REQUEST)


class FollowersListView(generics.ListAPIView):
    serializer_class = FollowSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        username = self.kwargs.get('username')
        user = User.objects.get(username=username)
        return Follow.objects.filter(followed=user)


class FollowingListView(generics.ListAPIView):
    serializer_class = FollowSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        username = self.kwargs.get('username')
        user = User.objects.get(username=username)
        return Follow.objects.filter(follower=user)


class XPLogView(generics.ListAPIView):
    serializer_class = XPLogSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return XPLog.objects.filter(user=self.request.user)[:50]


class LeaderboardView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        leaderboard = get_leaderboard()
        return Response({'leaderboard': leaderboard})


class WeeklyXPView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        weekly_data = get_weekly_xp_data(request.user)
        return Response({'weekly_xp': weekly_data})


class AnalyticsView(generics.RetrieveAPIView):
    serializer_class = AnalyticsSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        analytics, created = Analytics.objects.get_or_create(user=self.request.user)
        analytics.reset_daily_counters()
        return analytics


class ChangePasswordView(generics.GenericAPIView):
    serializer_class = PasswordChangeSerializer
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        # Logout from all devices for security
        UserDevice.objects.filter(user=user).update(is_active=False)
        
        response = Response({'message': 'Password changed successfully'})
        response.delete_cookie('access_token')
        response.delete_cookie('refresh_token')
        
        return response


@method_decorator(ratelimit(key='ip', rate='20/m', method='GET'), name='get')
class SearchUsersView(generics.ListAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        query = self.request.query_params.get('q', '')
        if len(query) < 2:
            return User.objects.none()
        
        # Check search limit
        analytics, created = Analytics.objects.get_or_create(user=self.request.user)
        if not analytics.can_perform_action('searches', 30):
            return User.objects.none()
        
        # Increment search counter
        analytics.increment_action('searches')
        
        return User.objects.filter(
            Q(username__icontains=query) | Q(email__icontains=query)
        ).exclude(id=self.request.user.id)[:20]


class DeleteAccountView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        password = request.data.get('password')
        
        if not request.user.check_password(password):
            return Response({'error': 'Invalid password'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Delete user account
        request.user.delete()
        
        response = Response({'message': 'Account deleted successfully'})
        response.delete_cookie('access_token')
        response.delete_cookie('refresh_token')
        
        return response
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model, authenticate
from django.utils import timezone
from django.db.models import Q, Count, Sum
from django.db import models
from datetime import datetime, timedelta
import math

from .models import (
    Profile, Post, Like, Comment, Message, Notification,
    Ad, AdClick, XPLog, Analytics, Settings, RateLimit
)
from .serializers import (
    UserSerializer, RegisterSerializer, ProfileSerializer,
    PostSerializer, LikeSerializer, CommentSerializer,
    MessageSerializer, NotificationSerializer, AdSerializer,
    XPLogSerializer, AnalyticsSerializer, SettingsSerializer
)

User = get_user_model()


def check_rate_limit(user, action, limit):
    """Check if user has exceeded rate limit for an action"""
    today = timezone.now().date()
    rate_limit, created = RateLimit.objects.get_or_create(
        user=user, action=action, date=today,
        defaults={'count': 0}
    )
    
    if rate_limit.count >= limit:
        return False
    
    rate_limit.count += 1
    rate_limit.save()
    return True


def add_xp_for_action(user, action, xp_amount, limit=None):
    """Add XP for user action with daily limit checking"""
    if limit and not check_rate_limit(user, f'xp_{action}', limit):
        return False
    
    # Check daily XP limit
    today = timezone.now().date()
    daily_xp = XPLog.objects.filter(
        user=user,
        created_at__date=today
    ).aggregate(total=models.Sum('xp_amount'))['total'] or 0
    
    if daily_xp >= 500:
        return False
    
    # Add XP
    remaining = min(xp_amount, 500 - daily_xp)
    if remaining > 0:
        user.add_xp(remaining)
        XPLog.objects.create(user=user, action=action, xp_amount=remaining)
    
    return True


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """User registration"""
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """User login with device tracking"""
    email = request.data.get('email')
    password = request.data.get('password')
    
    if not email or not password:
        return Response({'error': 'Email and password required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user = User.objects.get(email=email)
        
        # Check if account is locked
        if user.locked_until and user.locked_until > timezone.now():
            return Response({
                'error': 'Account locked. Try again later.'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Authenticate
        user_auth = authenticate(username=user.username, password=password)
        
        if user_auth:
            # Reset failed attempts
            user.failed_login_attempts = 0
            user.locked_until = None
            
            # Check device limit
            device_token = request.data.get('device_token', str(timezone.now().timestamp()))
            devices = user.devices or []
            
            if device_token not in devices:
                if len(devices) >= 2:
                    devices.pop(0)
                devices.append(device_token)
                user.devices = devices
            
            user.last_activity = timezone.now()
            user.save()
            
            # Add daily login XP
            add_xp_for_action(user, 'daily_login', 10, limit=1)
            
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserSerializer(user).data,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            })
        else:
            # Increment failed attempts
            user.failed_login_attempts += 1
            
            if user.failed_login_attempts >= 5:
                user.locked_until = timezone.now() + timedelta(minutes=10)
            
            user.save()
            
            return Response({
                'error': 'Invalid credentials'
            }, status=status.HTTP_401_UNAUTHORIZED)
    
    except User.DoesNotExist:
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


class ProfileViewSet(viewsets.ModelViewSet):
    """Profile CRUD operations"""
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Profile.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user profile"""
        profile = request.user.profile
        return Response(ProfileSerializer(profile).data)
    
    @action(detail=False, methods=['put'])
    def update_profile(self, request):
        """Update profile with rate limit"""
        profile = request.user.profile
        today = timezone.now().date()
        
        if profile.last_edit_date != today:
            profile.edit_count_today = 0
            profile.last_edit_date = today
        
        if profile.edit_count_today >= 2:
            return Response({
                'error': 'Profile edit limit reached for today'
            }, status=status.HTTP_429_TOO_MANY_REQUESTS)
        
        serializer = ProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            profile.edit_count_today += 1
            profile.save()
            
            # Add XP
            add_xp_for_action(request.user, 'profile_update', 5, limit=1)
            
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def follow(self, request, pk=None):
        """Follow a user"""
        try:
            target_profile = Profile.objects.get(pk=pk)
            my_profile = request.user.profile
            
            if target_profile == my_profile:
                return Response({'error': 'Cannot follow yourself'}, status=status.HTTP_400_BAD_REQUEST)
            
            my_profile.following.add(target_profile)
            
            # Add XP to followed user
            add_xp_for_action(target_profile.user, 'follower', 5)
            
            # Create notification
            Notification.objects.create(
                user=target_profile.user,
                notification_type='follow',
                from_user=request.user,
                message=f'{request.user.username} started following you'
            )
            
            return Response({'status': 'following'})
        except Profile.DoesNotExist:
            return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['post'])
    def unfollow(self, request, pk=None):
        """Unfollow a user"""
        try:
            target_profile = Profile.objects.get(pk=pk)
            my_profile = request.user.profile
            my_profile.following.remove(target_profile)
            return Response({'status': 'unfollowed'})
        except Profile.DoesNotExist:
            return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)


class PostViewSet(viewsets.ModelViewSet):
    """Post CRUD operations"""
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Post.objects.all().select_related('user').prefetch_related('post_likes')
    
    def create(self, request):
        """Create post with rate limit"""
        today = timezone.now().date()
        posts_today = Post.objects.filter(user=request.user, created_at__date=today).count()
        
        if posts_today >= 2:
            return Response({
                'error': 'Daily post limit reached'
            }, status=status.HTTP_429_TOO_MANY_REQUESTS)
        
        # Check total posts limit
        total_posts = Post.objects.filter(user=request.user).count()
        if total_posts >= 100:
            # Delete oldest post
            oldest_post = Post.objects.filter(user=request.user).order_by('created_at').first()
            oldest_post.delete()
        
        serializer = PostSerializer(data=request.data)
        if serializer.is_valid():
            post = serializer.save(user=request.user)
            
            # Add XP
            add_xp_for_action(request.user, 'post', 15, limit=2)
            
            return Response(PostSerializer(post).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        """Like a post"""
        try:
            post = Post.objects.get(pk=pk)
            
            # Check if already liked
            if Like.objects.filter(user=request.user, post=post).exists():
                return Response({'error': 'Already liked'}, status=status.HTTP_400_BAD_REQUEST)
            
            # Check rate limit
            if not check_rate_limit(request.user, 'like', 20):
                return Response({
                    'error': 'Daily like limit reached'
                }, status=status.HTTP_429_TOO_MANY_REQUESTS)
            
            # Create like
            Like.objects.create(user=request.user, post=post)
            post.likes_count += 1
            post.save()
            
            # Add XP to liker
            add_xp_for_action(request.user, 'like', 2, limit=20)
            
            # Add XP to post owner
            add_xp_for_action(post.user, 'receive_like', 3)
            
            # Create notification
            if post.user != request.user:
                Notification.objects.create(
                    user=post.user,
                    notification_type='like',
                    from_user=request.user,
                    post=post,
                    message=f'{request.user.username} liked your post'
                )
            
            return Response({'status': 'liked', 'likes_count': post.likes_count})
        except Post.DoesNotExist:
            return Response({'error': 'Post not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['post'])
    def unlike(self, request, pk=None):
        """Unlike a post"""
        try:
            post = Post.objects.get(pk=pk)
            like = Like.objects.filter(user=request.user, post=post).first()
            
            if like:
                like.delete()
                post.likes_count = max(0, post.likes_count - 1)
                post.save()
                return Response({'status': 'unliked', 'likes_count': post.likes_count})
            
            return Response({'error': 'Not liked'}, status=status.HTTP_400_BAD_REQUEST)
        except Post.DoesNotExist:
            return Response({'error': 'Post not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['post'])
    def comment(self, request, pk=None):
        """Comment on a post"""
        try:
            post = Post.objects.get(pk=pk)
            
            # Check rate limit
            if not check_rate_limit(request.user, 'comment', 15):
                return Response({
                    'error': 'Daily comment limit reached'
                }, status=status.HTTP_429_TOO_MANY_REQUESTS)
            
            text = request.data.get('text', '')
            if not text or len(text) > 200:
                return Response({'error': 'Invalid comment'}, status=status.HTTP_400_BAD_REQUEST)
            
            comment = Comment.objects.create(user=request.user, post=post, text=text)
            post.comments_count += 1
            post.save()
            
            # Add XP
            add_xp_for_action(request.user, 'comment', 3, limit=15)
            
            # Create notification
            if post.user != request.user:
                Notification.objects.create(
                    user=post.user,
                    notification_type='comment',
                    from_user=request.user,
                    post=post,
                    message=f'{request.user.username} commented on your post'
                )
            
            return Response(CommentSerializer(comment).data, status=status.HTTP_201_CREATED)
        except Post.DoesNotExist:
            return Response({'error': 'Post not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['get'])
    def comments(self, request, pk=None):
        """Get post comments"""
        try:
            post = Post.objects.get(pk=pk)
            comments = Comment.objects.filter(post=post).select_related('user')
            return Response(CommentSerializer(comments, many=True).data)
        except Post.DoesNotExist:
            return Response({'error': 'Post not found'}, status=status.HTTP_404_NOT_FOUND)


class MessageViewSet(viewsets.ModelViewSet):
    """Message CRUD operations"""
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Message.objects.filter(
            Q(sender=self.request.user) | Q(receiver=self.request.user)
        ).select_related('sender', 'receiver')
    
    def create(self, request):
        """Send message with rate limit"""
        if not check_rate_limit(request.user, 'message', 50):
            return Response({
                'error': 'Daily message limit reached'
            }, status=status.HTTP_429_TOO_MANY_REQUESTS)
        
        serializer = MessageSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            receiver_id = serializer.validated_data.get('receiver_id')
            
            try:
                receiver = User.objects.get(id=receiver_id)
                message = serializer.save(sender=request.user, receiver=receiver)
                
                # Add XP
                add_xp_for_action(request.user, 'message', 1, limit=50)
                
                # Create notification
                Notification.objects.create(
                    user=receiver,
                    notification_type='message',
                    from_user=request.user,
                    message=f'New message from {request.user.username}'
                )
                
                return Response(MessageSerializer(message).data, status=status.HTTP_201_CREATED)
            except User.DoesNotExist:
                return Response({'error': 'Receiver not found'}, status=status.HTTP_404_NOT_FOUND)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def conversations(self, request):
        """Get list of conversations"""
        messages = Message.objects.filter(
            Q(sender=request.user) | Q(receiver=request.user)
        ).order_by('created_at')
        
        # Group by conversation partner
        conversations = {}
        for msg in messages:
            partner = msg.receiver if msg.sender == request.user else msg.sender
            if partner.id not in conversations:
                conversations[partner.id] = {
                    'partner': UserSerializer(partner).data,
                    'last_message': MessageSerializer(msg).data,
                    'unread_count': 0
                }
            else:
                conversations[partner.id]['last_message'] = MessageSerializer(msg).data
            
            if msg.receiver == request.user and not msg.is_seen:
                conversations[partner.id]['unread_count'] += 1
        
        return Response(list(conversations.values()))


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """Notification operations"""
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')[:50]
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Mark notification as read"""
        try:
            notification = Notification.objects.get(pk=pk, user=request.user)
            notification.is_read = True
            notification.save()
            return Response({'status': 'marked_read'})
        except Notification.DoesNotExist:
            return Response({'error': 'Notification not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['post'])
    def clear_all(self, request):
        """Clear all notifications"""
        Notification.objects.filter(user=request.user).delete()
        return Response({'status': 'cleared'})


class AdViewSet(viewsets.ReadOnlyModelViewSet):
    """Ad operations"""
    serializer_class = AdSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Ad.objects.filter(is_active=True)
    
    @action(detail=True, methods=['post'])
    def click(self, request, pk=None):
        """Track ad click"""
        try:
            ad = Ad.objects.get(pk=pk)
            
            # Check if clicked in last 12 hours
            recent_click = AdClick.objects.filter(
                user=request.user,
                ad=ad,
                clicked_at__gte=timezone.now() - timedelta(hours=12)
            ).exists()
            
            if not recent_click:
                AdClick.objects.create(user=request.user, ad=ad)
            
            return Response({'status': 'clicked', 'link': ad.link})
        except Ad.DoesNotExist:
            return Response({'error': 'Ad not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def search(request):
    """Search users and posts"""
    query = request.GET.get('q', '')
    
    if not query:
        return Response({'error': 'Query required'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Check rate limit
    if not check_rate_limit(request.user, 'search', 30):
        return Response({
            'error': 'Daily search limit reached'
        }, status=status.HTTP_429_TOO_MANY_REQUESTS)
    
    # Search users
    users = User.objects.filter(
        Q(username__icontains=query) | Q(email__icontains=query)
    )[:20]
    
    # Search posts
    posts = Post.objects.filter(text__icontains=query)[:20]
    
    return Response({
        'users': UserSerializer(users, many=True).data,
        'posts': PostSerializer(posts, many=True, context={'request': request}).data,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def leaderboard(request):
    """Get XP leaderboard"""
    top_users = User.objects.order_by('-xp')[:50]
    return Response(UserSerializer(top_users, many=True).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics(request):
    """Get user analytics"""
    user = request.user
    
    # Get weekly XP
    week_start = timezone.now().date() - timedelta(days=timezone.now().weekday())
    analytics, created = Analytics.objects.get_or_create(
        user=user,
        week_start=week_start
    )
    
    # Calculate weekly XP
    week_logs = XPLog.objects.filter(
        user=user,
        created_at__gte=timezone.make_aware(datetime.combine(week_start, datetime.min.time()))
    )
    
    weekly_xp = {}
    for log in week_logs:
        day = log.created_at.strftime('%A')
        weekly_xp[day] = weekly_xp.get(day, 0) + log.xp_amount
    
    analytics.weekly_xp = weekly_xp
    analytics.total_weekly_xp = sum(weekly_xp.values())
    analytics.save()
    
    return Response(AnalyticsSerializer(analytics).data)


class SettingsViewSet(viewsets.ModelViewSet):
    """Settings operations"""
    serializer_class = SettingsSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Settings.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user settings"""
        settings, created = Settings.objects.get_or_create(user=request.user)
        return Response(SettingsSerializer(settings).data)
    
    @action(detail=False, methods=['put'])
    def update_settings(self, request):
        """Update settings"""
        settings, created = Settings.objects.get_or_create(user=request.user)
        serializer = SettingsSerializer(settings, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

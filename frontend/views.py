"""
Views for frontend app
"""

from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.utils import timezone
from django.shortcuts import render
from .models import UserSettings, FeedCache, SearchHistory
from .serializers import UserSettingsSerializer, FeedCacheSerializer, SearchHistorySerializer


def serve_react_app(request):
    """Serve the React application"""
    return render(request, 'index.html')


class UserSettingsView(generics.RetrieveUpdateAPIView):
    """User settings view"""
    serializer_class = UserSettingsSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        settings, created = UserSettings.objects.get_or_create(user=self.request.user)
        return settings


class SearchHistoryView(generics.ListAPIView):
    """User search history view"""
    serializer_class = SearchHistorySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return SearchHistory.objects.filter(
            user=self.request.user
        ).order_by('-created_at')[:20]


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def clear_search_history(request):
    """Clear user's search history"""
    SearchHistory.objects.filter(user=request.user).delete()
    return Response({'message': 'Search history cleared'})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def save_feed_cache(request):
    """Save feed cache for user"""
    cache_key = request.data.get('cache_key')
    data = request.data.get('data')
    
    if not cache_key or not data:
        return Response(
            {'error': 'Cache key and data are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Set expiration to 24 hours from now
    expires_at = timezone.now() + timezone.timedelta(hours=24)
    
    # Create or update cache
    cache, created = FeedCache.objects.update_or_create(
        user=request.user,
        cache_key=cache_key,
        defaults={
            'data': data,
            'expires_at': expires_at
        }
    )
    
    return Response({
        'message': 'Feed cache saved',
        'created': created
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_feed_cache(request, cache_key):
    """Get feed cache for user"""
    try:
        cache = FeedCache.objects.get(
            user=request.user,
            cache_key=cache_key
        )
        
        # Check if cache is expired
        if cache.is_expired():
            cache.delete()
            return Response(
                {'error': 'Cache expired'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = FeedCacheSerializer(cache)
        return Response(serializer.data)
    
    except FeedCache.DoesNotExist:
        return Response(
            {'error': 'Cache not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def clear_feed_cache(request):
    """Clear user's feed cache"""
    FeedCache.objects.filter(user=request.user).delete()
    return Response({'message': 'Feed cache cleared'})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def app_stats(request):
    """Get app statistics for user"""
    user = request.user
    
    # Get various counts
    posts_count = user.posts.count()
    followers_count = user.followers.count()
    following_count = user.following.count()
    notifications_count = user.notifications.filter(is_read=False).count()
    unread_messages = 0
    
    # Count unread messages
    for chat in user.chats.filter(is_active=True):
        unread_messages += chat.get_unread_count(user)
    
    # Get cache status
    cache_count = FeedCache.objects.filter(user=user).count()
    
    # Get search history count
    search_count = SearchHistory.objects.filter(user=user).count()
    
    return Response({
        'posts_count': posts_count,
        'followers_count': followers_count,
        'following_count': following_count,
        'notifications_count': notifications_count,
        'unread_messages': unread_messages,
        'cache_count': cache_count,
        'search_count': search_count
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def cleanup_old_data(request):
    """Cleanup old data for user"""
    user = request.user
    
    # Cleanup expired feed cache
    expired_cache = FeedCache.objects.filter(
        user=user,
        expires_at__lt=timezone.now()
    ).delete()[0]
    
    # Cleanup old search history (older than 30 days)
    from datetime import timedelta
    cutoff_date = timezone.now() - timedelta(days=30)
    old_searches = SearchHistory.objects.filter(
        user=user,
        created_at__lt=cutoff_date
    ).delete()[0]
    
    return Response({
        'message': 'Old data cleaned up',
        'expired_cache_removed': expired_cache,
        'old_searches_removed': old_searches
    })
"""
Views for profiles app
"""

from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from django.db.models import Q
from .models import Profile, Follow
from .serializers import (
    ProfileSerializer, FollowSerializer, CreateFollowSerializer, UserSearchSerializer
)
from frontend.models import SearchHistory

User = get_user_model()


class ProfileView(generics.RetrieveUpdateAPIView):
    """Profile view for current user"""
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user.profile


class UserProfileView(generics.RetrieveAPIView):
    """Public profile view for any user"""
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        user_id = self.kwargs['user_id']
        try:
            user = User.objects.get(id=user_id)
            return user.profile
        except User.DoesNotExist:
            from rest_framework.exceptions import NotFound
            raise NotFound("User not found")


class FollowView(generics.CreateAPIView):
    """Follow a user"""
    serializer_class = CreateFollowSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            follow = serializer.save()
            return Response(
                FollowSerializer(follow).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UnfollowView(generics.DestroyAPIView):
    """Unfollow a user"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        user_id = self.kwargs['user_id']
        return Follow.objects.get(
            follower=self.request.user,
            following_id=user_id
        )
    
    def destroy(self, request, *args, **kwargs):
        try:
            follow = self.get_object()
            follow.delete()
            return Response({'message': 'Unfollowed successfully'})
        except Follow.DoesNotExist:
            return Response(
                {'error': 'You are not following this user'},
                status=status.HTTP_400_BAD_REQUEST
            )


class FollowersView(generics.ListAPIView):
    """Get user's followers"""
    serializer_class = FollowSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user_id = self.kwargs['user_id']
        return Follow.objects.filter(following_id=user_id).select_related('follower')


class FollowingView(generics.ListAPIView):
    """Get users that a user is following"""
    serializer_class = FollowSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user_id = self.kwargs['user_id']
        return Follow.objects.filter(follower_id=user_id).select_related('following')


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def search_users(request):
    """Search for users"""
    serializer = UserSearchSerializer(data=request.data)
    if serializer.is_valid():
        query = serializer.validated_data['query']
        
        # Save search to history
        SearchHistory.objects.create(
            user=request.user,
            query=query,
            search_type='user'
        )
        
        # Search users
        users = User.objects.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        ).exclude(id=request.user.id)[:20]
        
        # Check follow status for each user
        user_ids = [user.id for user in users]
        following_ids = set(
            Follow.objects.filter(
                follower=request.user,
                following_id__in=user_ids
            ).values_list('following_id', flat=True)
        )
        
        results = []
        for user in users:
            results.append({
                'id': user.id,
                'username': user.username,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'avatar': user.profile.avatar.url if user.profile.avatar else None,
                'is_following': user.id in following_ids,
                'followers_count': user.profile.followers_count,
            })
        
        return Response({'users': results})
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def search_suggestions(request):
    """Get search suggestions based on user's search history"""
    query = request.GET.get('q', '')
    
    if len(query) >= 2:
        # Get suggestions from search history
        suggestions = SearchHistory.get_suggestions(request.user, query, limit=5)
        
        # Also search for users matching the query
        users = User.objects.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        ).exclude(id=request.user.id)[:5]
        
        user_suggestions = [user.username for user in users]
        
        # Combine and deduplicate suggestions
        all_suggestions = list(set(suggestions + user_suggestions))[:10]
        
        return Response({'suggestions': all_suggestions})
    
    return Response({'suggestions': []})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def is_following(request, user_id):
    """Check if current user is following another user"""
    try:
        user = User.objects.get(id=user_id)
        is_following = Follow.objects.filter(
            follower=request.user,
            following=user
        ).exists()
        
        return Response({'is_following': is_following})
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'},
            status=status.HTTP_404_NOT_FOUND
        )
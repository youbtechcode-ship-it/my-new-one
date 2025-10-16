"""
Views for posts app
"""

from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Q, F
from .models import Post, Like, Comment, Share
from .serializers import (
    PostSerializer, CommentSerializer, LikeSerializer, ShareSerializer,
    PostCreateSerializer, CommentCreateSerializer
)
from frontend.models import SearchHistory

class PostListView(generics.ListCreateAPIView):
    """List and create posts"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PostCreateSerializer
        return PostSerializer
    
    def get_queryset(self):
        # Get posts from users that the current user follows, plus their own posts
        following_ids = self.request.user.following.values_list('following_id', flat=True)
        following_ids = list(following_ids) + [self.request.user.id]
        
        return Post.objects.filter(
            user_id__in=following_ids
        ).select_related('user', 'user__profile').prefetch_related(
            'likes', 'comments', 'shares'
        ).order_by('-created_at')
    
    def perform_create(self, serializer):
        serializer.save()


class PostDetailView(generics.RetrieveDestroyAPIView):
    """Retrieve and delete a specific post"""
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Post.objects.select_related('user', 'user__profile').prefetch_related(
            'likes', 'comments', 'shares'
        )
    
    def destroy(self, request, *args, **kwargs):
        post = self.get_object()
        if post.user != request.user:
            return Response(
                {'error': 'You can only delete your own posts'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().destroy(request, *args, **kwargs)


class CommentListView(generics.ListCreateAPIView):
    """List and create comments for a post"""
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        post_id = self.kwargs['post_id']
        return Comment.objects.filter(
            post_id=post_id
        ).select_related('user', 'user__profile').order_by('-created_at')
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CommentCreateSerializer
        return CommentSerializer
    
    def perform_create(self, serializer):
        post_id = self.kwargs['post_id']
        try:
            post = Post.objects.get(id=post_id)
            serializer.save(post=post)
        except Post.DoesNotExist:
            from rest_framework.exceptions import NotFound
            raise NotFound("Post not found")


class LikeView(generics.CreateAPIView):
    """Like a post"""
    serializer_class = LikeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        post_id = kwargs['post_id']
        try:
            post = Post.objects.get(id=post_id)
            
            # Check if already liked
            if post.likes.filter(user=request.user).exists():
                return Response(
                    {'error': 'Post already liked'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Like the post
            leveled_up = post.like(request.user)
            
            return Response({
                'message': 'Post liked successfully',
                'likes_count': post.likes_count,
                'leveled_up': leveled_up
            })
        except Post.DoesNotExist:
            return Response(
                {'error': 'Post not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class UnlikeView(generics.DestroyAPIView):
    """Unlike a post"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        post_id = self.kwargs['post_id']
        return Like.objects.get(post_id=post_id, user=self.request.user)
    
    def destroy(self, request, *args, **kwargs):
        try:
            like = self.get_object()
            post = like.post
            like.delete()
            
            return Response({
                'message': 'Post unliked successfully',
                'likes_count': post.likes_count
            })
        except Like.DoesNotExist:
            return Response(
                {'error': 'Post not liked'},
                status=status.HTTP_400_BAD_REQUEST
            )


class ShareView(generics.CreateAPIView):
    """Share a post"""
    serializer_class = ShareSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        post_id = kwargs['post_id']
        try:
            post = Post.objects.get(id=post_id)
            
            # Check if already shared
            if post.shares.filter(user=request.user).exists():
                return Response(
                    {'error': 'Post already shared'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Share the post
            leveled_up = post.share(request.user)
            
            return Response({
                'message': 'Post shared successfully',
                'shares_count': post.shares_count,
                'leveled_up': leveled_up
            })
        except Post.DoesNotExist:
            return Response(
                {'error': 'Post not found'},
                status=status.HTTP_404_NOT_FOUND
            )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def search_posts(request):
    """Search for posts"""
    query = request.data.get('query', '')
    
    if len(query) < 2:
        return Response({'posts': []})
    
    # Save search to history
    SearchHistory.objects.create(
        user=request.user,
        query=query,
        search_type='post'
    )
    
    # Search posts
    posts = Post.objects.filter(
        Q(text__icontains=query) |
        Q(user__username__icontains=query)
    ).select_related('user', 'user__profile').prefetch_related(
        'likes', 'comments', 'shares'
    ).order_by('-created_at')[:20]
    
    serializer = PostSerializer(posts, many=True, context={'request': request})
    return Response({'posts': serializer.data})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def trending_posts(request):
    """Get trending posts based on likes and XP"""
    posts = Post.objects.annotate(
        trending_score=F('likes_count') + F('comments_count') * 2
    ).order_by('-trending_score', '-created_at')[:20]
    
    serializer = PostSerializer(posts, many=True, context={'request': request})
    return Response({'posts': serializer.data})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_posts(request, user_id):
    """Get posts by a specific user"""
    posts = Post.objects.filter(
        user_id=user_id
    ).select_related('user', 'user__profile').prefetch_related(
        'likes', 'comments', 'shares'
    ).order_by('-created_at')
    
    serializer = PostSerializer(posts, many=True, context={'request': request})
    return Response({'posts': serializer.data})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def feed_with_ads(request):
    """Get feed with injected ads"""
    page = int(request.GET.get('page', 1))
    limit = int(request.GET.get('limit', 20))
    
    # Get posts
    following_ids = request.user.following.values_list('following_id', flat=True)
    following_ids = list(following_ids) + [request.user.id]
    
    posts = Post.objects.filter(
        user_id__in=following_ids
    ).select_related('user', 'user__profile').prefetch_related(
        'likes', 'comments', 'shares'
    ).order_by('-created_at')
    
    # Calculate offset
    offset = (page - 1) * limit
    
    # Get posts for this page
    page_posts = posts[offset:offset + limit]
    
    # Inject ads after every 5th post
    feed_items = []
    for i, post in enumerate(page_posts):
        feed_items.append({
            'type': 'post',
            'data': PostSerializer(post, context={'request': request}).data
        })
        
        # Inject ad after every 5th post
        if (i + 1) % 5 == 0:
            ad = get_random_ad()
            if ad:
                feed_items.append({
                    'type': 'ad',
                    'data': {
                        'id': ad.id,
                        'title': ad.title,
                        'caption': ad.caption,
                        'image': request.build_absolute_uri(ad.image.url) if ad.image else None,
                        'link': ad.link,
                    }
                })
    
    return Response({'feed': feed_items})


def get_random_ad():
    """Get a random active ad"""
    from ads.models import Ad
    return Ad.get_random_ad()
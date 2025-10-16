from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator
from django.db.models import Q
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import Post, Like, Comment, Share, Hashtag
from .serializers import PostSerializer, CommentSerializer, LikeSerializer, ShareSerializer, HashtagSerializer
from accounts.models import Analytics


class PostListCreateView(generics.ListCreateAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Post.objects.select_related('user', 'user__profile').prefetch_related('likes', 'comments')
    
    def perform_create(self, serializer):
        post = serializer.save()
        
        # Send real-time update to feed
        channel_layer = get_channel_layer()
        post_data = PostSerializer(post, context={'request': self.request}).data
        
        async_to_sync(channel_layer.group_send)(
            'feed',
            {
                'type': 'new_post',
                'post': post_data
            }
        )


class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Post.objects.select_related('user', 'user__profile').prefetch_related('likes', 'comments')
    
    def perform_update(self, serializer):
        # Only allow post owner to update
        if serializer.instance.user != self.request.user:
            raise permissions.PermissionDenied("You can only edit your own posts")
        
        serializer.save()
    
    def perform_destroy(self, instance):
        # Only allow post owner to delete
        if instance.user != self.request.user:
            raise permissions.PermissionDenied("You can only delete your own posts")
        
        instance.delete()


class UserPostsView(generics.ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        username = self.kwargs.get('username')
        return Post.objects.filter(user__username=username).select_related('user', 'user__profile')


@method_decorator(ratelimit(key='user', rate='20/m', method='POST'), name='post')
class LikePostView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, post_id):
        try:
            post = Post.objects.get(id=post_id)
        except Post.DoesNotExist:
            return Response({'error': 'Post not found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Check if already liked
        if Like.objects.filter(user=request.user, post=post).exists():
            return Response({'error': 'Post already liked'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Create like
        try:
            like = Like.objects.create(user=request.user, post=post)
            
            # Send real-time update
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                'feed',
                {
                    'type': 'post_update',
                    'post_id': post.id,
                    'likes_count': post.likes_count,
                    'action': 'like'
                }
            )
            
            return Response({'message': 'Post liked successfully'})
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class UnlikePostView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, post_id):
        try:
            post = Post.objects.get(id=post_id)
        except Post.DoesNotExist:
            return Response({'error': 'Post not found'}, status=status.HTTP_404_NOT_FOUND)
        
        try:
            like = Like.objects.get(user=request.user, post=post)
            like.delete()
            
            # Send real-time update
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                'feed',
                {
                    'type': 'post_update',
                    'post_id': post.id,
                    'likes_count': post.likes_count,
                    'action': 'unlike'
                }
            )
            
            return Response({'message': 'Post unliked successfully'})
        except Like.DoesNotExist:
            return Response({'error': 'Post not liked'}, status=status.HTTP_400_BAD_REQUEST)


class PostCommentsView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        post_id = self.kwargs.get('post_id')
        return Comment.objects.filter(post_id=post_id).select_related('user', 'user__profile')
    
    def perform_create(self, serializer):
        post_id = self.kwargs.get('post_id')
        try:
            post = Post.objects.get(id=post_id)
        except Post.DoesNotExist:
            raise serializers.ValidationError("Post not found")
        
        try:
            comment = serializer.save(post=post)
            
            # Send real-time update
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                'feed',
                {
                    'type': 'post_update',
                    'post_id': post.id,
                    'comments_count': post.comments_count,
                    'action': 'comment'
                }
            )
            
        except ValueError as e:
            raise serializers.ValidationError(str(e))


class CommentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Comment.objects.select_related('user', 'user__profile')
    
    def perform_update(self, serializer):
        # Only allow comment owner to update
        if serializer.instance.user != self.request.user:
            raise permissions.PermissionDenied("You can only edit your own comments")
        
        serializer.save()
    
    def perform_destroy(self, instance):
        # Only allow comment owner to delete
        if instance.user != self.request.user:
            raise permissions.PermissionDenied("You can only delete your own comments")
        
        instance.delete()


class SharePostView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, post_id):
        try:
            post = Post.objects.get(id=post_id)
        except Post.DoesNotExist:
            return Response({'error': 'Post not found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Check if already shared
        if Share.objects.filter(user=request.user, post=post).exists():
            return Response({'error': 'Post already shared'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Create share
        share = Share.objects.create(user=request.user, post=post)
        
        # Send real-time update
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            'feed',
            {
                'type': 'post_update',
                'post_id': post.id,
                'shares_count': post.shares_count,
                'action': 'share'
            }
        )
        
        return Response({'message': 'Post shared successfully'})


class UnsharePostView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, post_id):
        try:
            post = Post.objects.get(id=post_id)
        except Post.DoesNotExist:
            return Response({'error': 'Post not found'}, status=status.HTTP_404_NOT_FOUND)
        
        try:
            share = Share.objects.get(user=request.user, post=post)
            share.delete()
            
            # Send real-time update
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                'feed',
                {
                    'type': 'post_update',
                    'post_id': post.id,
                    'shares_count': post.shares_count,
                    'action': 'unshare'
                }
            )
            
            return Response({'message': 'Post unshared successfully'})
        except Share.DoesNotExist:
            return Response({'error': 'Post not shared'}, status=status.HTTP_400_BAD_REQUEST)


@method_decorator(ratelimit(key='user', rate='30/m', method='GET'), name='get')
class SearchPostsView(generics.ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        query = self.request.query_params.get('q', '')
        if len(query) < 2:
            return Post.objects.none()
        
        # Check search limit
        analytics, created = Analytics.objects.get_or_create(user=self.request.user)
        if not analytics.can_perform_action('searches', 30):
            return Post.objects.none()
        
        # Increment search counter
        analytics.increment_action('searches')
        
        return Post.objects.filter(
            Q(text__icontains=query)
        ).select_related('user', 'user__profile')[:20]


class TrendingPostsView(generics.ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # Get posts with high engagement (likes + comments)
        from django.db.models import F
        return Post.objects.annotate(
            engagement=F('likes_count') + F('comments_count')
        ).order_by('-engagement', '-created_at')[:20]


class HashtagListView(generics.ListAPIView):
    serializer_class = HashtagSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Hashtag.objects.order_by('-posts_count')[:20]


class HashtagPostsView(generics.ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        hashtag_name = self.kwargs.get('hashtag_name')
        return Post.objects.filter(
            hashtags__hashtag__name=hashtag_name
        ).select_related('user', 'user__profile')
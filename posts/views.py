from django.utils import timezone
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle
from django.db.models import F

from .models import Post, Like, Comment
from .serializers import PostSerializer, CommentSerializer
from xp.utils import award_xp


class DailyPostLimitThrottle(UserRateThrottle):
    scope = 'posts'


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related('user').order_by('-id')
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        user = self.request.user
        today = timezone.now().date()
        # 2 posts/day limit, max 100 posts
        posts_today = Post.objects.filter(user=user, created_at__date=today).count()
        total_posts = Post.objects.filter(user=user).count()
        if posts_today >= 2:
            raise PermissionError('Daily post limit reached')
        if total_posts >= 100:
            # delete oldest
            oldest = Post.objects.filter(user=user).order_by('id').first()
            if oldest:
                oldest.delete()
        post = serializer.save(user=user)
        # broadcast to feed
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            'feed',
            {
                'type': 'new.post',
                'post_id': post.id,
                'user_id': user.id,
                'text': post.text,
            }
        )
        award_xp(user, 'post')

    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        user = request.user
        post = self.get_object()
        like, created = Like.objects.get_or_create(user=user, post=post)
        if created:
            Post.objects.filter(id=post.id).update(like_count=F('like_count') + 1)
            award_xp(user, 'like')
            award_xp(post.user, 'like_received')
            return Response({"liked": True})
        else:
            like.delete()
            Post.objects.filter(id=post.id).update(like_count=F('like_count') - 1)
            return Response({"liked": False})

    @action(detail=True, methods=['post'])
    def comment(self, request, pk=None):
        post = self.get_object()
        serializer = CommentSerializer(data={"text": request.data.get('text', ''), "post": post.id})
        serializer.is_valid(raise_exception=True)
        Comment.objects.create(user=request.user, post=post, text=serializer.validated_data['text'])
        Post.objects.filter(id=post.id).update(comment_count=F('comment_count') + 1)
        award_xp(request.user, 'comment')
        return Response({"ok": True})

from django.db import models
from django.utils import timezone
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.throttling import ScopedRateThrottle
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

from .models import Post, Like, Comment
from .serializers import PostSerializer, CommentSerializer
from .utils import compress_image_file


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related("user").all()
    serializer_class = PostSerializer
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "feed"

    def get_permissions(self):
        if self.action in ["create", "like", "unlike", "comment"]:
            return [IsAuthenticated()]
        return super().get_permissions()

    def perform_create(self, serializer):
        user = self.request.user
        if len(self.request.data.get("text", "")) > 200:
            raise ValueError("Text exceeds 200 characters")
        today = timezone.now().date()
        if Post.objects.filter(user=user, created_at__date=today).count() >= 2:
            raise ValueError("Daily post limit reached")

        image = self.request.FILES.get("image")
        if image:
            comp = compress_image_file(image, max_bytes=300 * 1024)
            if comp is not None:
                serializer.validated_data["image"] = comp
        post = serializer.save(user=user)

        ids = list(Post.objects.filter(user=user).order_by("-created_at").values_list("id", flat=True))
        if len(ids) > 100:
            Post.objects.filter(id__in=ids[100:]).delete()

        layer = get_channel_layer()
        async_to_sync(layer.group_send)(
            "feed", {"type": "new.post", "post": PostSerializer(post).data}
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        post = self.get_object()
        like, created = Like.objects.get_or_create(user=request.user, post=post)
        if created:
            Post.objects.filter(id=post.id).update(likes_count=models.F("likes_count") + 1)
        return Response({"liked": True, "likes_count": Post.objects.get(id=post.id).likes_count})

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def unlike(self, request, pk=None):
        post = self.get_object()
        deleted, _ = Like.objects.filter(user=request.user, post=post).delete()
        if deleted:
            Post.objects.filter(id=post.id).update(likes_count=models.F("likes_count") - 1)
        return Response({"liked": False, "likes_count": Post.objects.get(id=post.id).likes_count})

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def comment(self, request, pk=None):
        post = self.get_object()
        text = request.data.get("text", "").strip()
        if not text:
            return Response({"detail": "Empty comment"}, status=400)
        if len(text) > 280:
            return Response({"detail": "Comment too long"}, status=400)
        comment = Comment.objects.create(user=request.user, post=post, text=text)
        Post.objects.filter(id=post.id).update(comments_count=models.F("comments_count") + 1)
        return Response(CommentSerializer(comment).data, status=201)

    @action(detail=False, methods=["get"])
    def with_ads(self, request):
        from ads.models import Ad

        posts = list(self.get_queryset()[:50])
        ads = list(Ad.objects.filter(active=True).order_by("-created_at")[:10])
        ad_idx = 0
        result = []
        for i, post in enumerate(posts, start=1):
            result.append({"type": "post", "data": PostSerializer(post).data})
            if i % 5 == 0 and ad_idx < len(ads):
                ad = ads[ad_idx]
                result.append({
                    "type": "ad",
                    "data": {
                        "id": ad.id,
                        "title": ad.title,
                        "caption": ad.caption,
                        "image": ad.image.url if ad.image else None,
                        "link": ad.link,
                    },
                })
                ad_idx += 1
        return Response(result)

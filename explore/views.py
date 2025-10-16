from django.core.cache import cache
from django.db.models import Q, F
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework import permissions
from rest_framework.throttling import UserRateThrottle
from rest_framework.response import Response
from posts.models import Post
from django.contrib.auth import get_user_model

User = get_user_model()


class SearchThrottle(UserRateThrottle):
    scope = 'search'


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
@throttle_classes([SearchThrottle])
def search(request):
    q = request.GET.get('q', '').strip()
    if not q:
        return Response({'users': [], 'posts': []})
    cache_key = f"search:{q.lower()}"
    cached = cache.get(cache_key)
    if cached:
        return Response(cached)
    users = list(User.objects.filter(Q(username__icontains=q) | Q(email__icontains=q)).values('id', 'username'))[:20]
    posts = list(Post.objects.filter(Q(text__icontains=q)).values('id', 'text', 'like_count'))[:20]
    data = {'users': users, 'posts': posts}
    cache.set(cache_key, data, 60*60*24)
    return Response(data)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def trending(request):
    posts = list(Post.objects.order_by(F('like_count').desc())[:20].values('id', 'text', 'like_count'))
    return Response({'posts': posts})

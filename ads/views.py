from datetime import datetime
from django.utils import timezone
from django.core.cache import cache
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response

from .models import Ad, AdClick
from .serializers import AdSerializer
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


class AdViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Ad.objects.filter(active=True).order_by('-updated_at')
    serializer_class = AdSerializer
    permission_classes = [permissions.AllowAny]

    def list(self, request, *args, **kwargs):
        cache_key = 'ads:list:day:' + timezone.now().strftime('%Y-%j')
        data = cache.get(cache_key)
        if not data:
            ads = list(self.get_queryset())
            # rotate by day-of-year
            if ads:
                day = int(timezone.now().strftime('%j'))
                r = day % len(ads)
                ads = ads[r:] + ads[:r]
            data = AdSerializer(ads, many=True, context={'request': request}).data
            cache.set(cache_key, data, 60*60*24)
        return Response(data)

    @action(detail=True, methods=['post'])
    def click(self, request, pk=None):
        ad = self.get_object()
        user = request.user if request.user.is_authenticated else None
        user_id = user.id if user else 0
        # allow only 1 click per 12h
        since = timezone.now() - timezone.timedelta(hours=12)
        recent = AdClick.objects.filter(ad=ad, user_id=user_id, created_at__gte=since).exists()
        if recent:
            return Response({"ok": False, "detail": "Click cooldown"}, status=status.HTTP_429_TOO_MANY_REQUESTS)
        AdClick.objects.create(ad=ad, user_id=user_id)
        return Response({"ok": True})


def broadcast_ad_update(ad: Ad):
    layer = get_channel_layer()
    async_to_sync(layer.group_send)(
        'ads',
        {'type': 'new.ad', 'id': ad.id}
    )

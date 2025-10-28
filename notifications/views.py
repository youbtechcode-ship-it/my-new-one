from datetime import timedelta
from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from .models import Notification
from .serializers import NotificationSerializer


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        seven_days_ago = timezone.now() - timedelta(days=7)
        # retention: last 7 days, max 50
        qs = Notification.objects.filter(user=user, created_at__gte=seven_days_ago).order_by('-created_at')[:50]
        return qs

    @action(detail=False, methods=['post'])
    def clear(self, request):
        Notification.objects.filter(user=request.user).delete()
        return Response({"ok": True})

    @action(detail=True, methods=['post'])
    def read(self, request, pk=None):
        n = self.get_object()
        n.read = True
        n.save(update_fields=["read"]) 
        return Response({"ok": True})


def push_notification(user_id: int, type_: str, text: str, link: str = ""):
    Notification.objects.create(user_id=user_id, type=type_, text=text, link=link)
    layer = get_channel_layer()
    async_to_sync(layer.group_send)(
        'notify',
        {'type': 'new.notification', 'user_id': user_id}
    )

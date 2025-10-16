from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Notification
from .serializers import NotificationSerializer


class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)


class NotificationDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)
    
    def perform_update(self, serializer):
        # Only allow marking as read/unread
        instance = serializer.instance
        is_read = self.request.data.get('is_read')
        if is_read is not None:
            instance.is_read = is_read
            instance.save()


class MarkNotificationAsReadView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, notification_id):
        try:
            notification = Notification.objects.get(id=notification_id, user=request.user)
            notification.mark_as_read()
            return Response({'message': 'Notification marked as read'})
        except Notification.DoesNotExist:
            return Response({'error': 'Notification not found'}, status=status.HTTP_404_NOT_FOUND)


class MarkAllNotificationsAsReadView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        Notification.mark_all_as_read(request.user)
        return Response({'message': 'All notifications marked as read'})


class UnreadNotificationCountView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        count = Notification.get_unread_count(request.user)
        return Response({'unread_count': count})


class ClearAllNotificationsView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        Notification.objects.filter(user=request.user).delete()
        return Response({'message': 'All notifications cleared'})
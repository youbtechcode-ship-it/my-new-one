"""
Views for notifications app
"""

from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Q
from .models import Notification
from .serializers import NotificationSerializer, NotificationCreateSerializer


class NotificationListView(generics.ListAPIView):
    """List user's notifications"""
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Notification.objects.filter(
            user=self.request.user
        ).select_related('from_user', 'from_user__profile').order_by('-created_at')


class NotificationDetailView(generics.RetrieveUpdateAPIView):
    """Retrieve and update a specific notification"""
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mark_notification_read(request, notification_id):
    """Mark a specific notification as read"""
    try:
        notification = Notification.objects.get(
            id=notification_id,
            user=request.user
        )
        notification.mark_as_read()
        return Response({'message': 'Notification marked as read'})
    
    except Notification.DoesNotExist:
        return Response(
            {'error': 'Notification not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mark_all_notifications_read(request):
    """Mark all user notifications as read"""
    Notification.objects.filter(
        user=request.user,
        is_read=False
    ).update(is_read=True)
    
    return Response({'message': 'All notifications marked as read'})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def unread_count(request):
    """Get unread notifications count"""
    count = Notification.objects.filter(
        user=request.user,
        is_read=False
    ).count()
    
    return Response({'unread_count': count})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def notification_stats(request):
    """Get notification statistics"""
    user = request.user
    
    # Get counts by type
    stats = {}
    for notification_type, _ in Notification.NOTIFICATION_TYPES:
        count = Notification.objects.filter(
            user=user,
            notification_type=notification_type,
            is_read=False
        ).count()
        stats[notification_type] = count
    
    # Get total unread count
    total_unread = Notification.objects.filter(
        user=user,
        is_read=False
    ).count()
    
    return Response({
        'by_type': stats,
        'total_unread': total_unread
    })


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def clear_old_notifications(request):
    """Clear notifications older than 7 days"""
    from django.utils import timezone
    from datetime import timedelta
    
    cutoff_date = timezone.now() - timedelta(days=7)
    deleted_count = Notification.objects.filter(
        user=request.user,
        created_at__lt=cutoff_date
    ).delete()[0]
    
    return Response({
        'message': f'Cleared {deleted_count} old notifications'
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def search_notifications(request):
    """Search notifications by text"""
    query = request.GET.get('q', '')
    
    if len(query) < 2:
        return Response({'notifications': []})
    
    notifications = Notification.objects.filter(
        user=request.user,
        Q(title__icontains=query) | Q(message__icontains=query)
    ).select_related('from_user', 'from_user__profile').order_by('-created_at')[:20]
    
    serializer = NotificationSerializer(notifications, many=True)
    return Response({'notifications': serializer.data})
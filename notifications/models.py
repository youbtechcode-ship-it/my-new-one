from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('like', 'Like'),
        ('comment', 'Comment'),
        ('follow', 'Follow'),
        ('message', 'Message'),
        ('xp', 'XP Update'),
        ('share', 'Share'),
        ('level_up', 'Level Up'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Optional related objects
    related_user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications_about')
    related_post = models.ForeignKey('posts.Post', on_delete=models.CASCADE, null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        # Limit notifications per user (max 50)
        if not self.pk:  # New notification
            user_notifications_count = Notification.objects.filter(user=self.user).count()
            if user_notifications_count >= 50:
                # Delete oldest notifications
                oldest_notifications = Notification.objects.filter(user=self.user).order_by('created_at')[:10]
                for notif in oldest_notifications:
                    notif.delete()
        
        super().save(*args, **kwargs)
        
        # Send real-time notification
        self.send_realtime_notification()
        
        # Auto-delete after 7 days
        from django.core.cache import cache
        cache.set(f'notification_cleanup_{self.id}', True, timeout=7*24*60*60)  # 7 days
    
    def send_realtime_notification(self):
        """Send real-time notification via WebSocket"""
        from channels.layers import get_channel_layer
        from asgiref.sync import async_to_sync
        
        channel_layer = get_channel_layer()
        
        notification_data = {
            'type': 'new_notification',
            'id': self.id,
            'notification_type': self.type,
            'message': self.message,
            'is_read': self.is_read,
            'created_at': self.created_at.isoformat(),
            'related_user': {
                'id': self.related_user.id,
                'username': self.related_user.username,
                'avatar': self.related_user.profile.avatar.url if self.related_user and self.related_user.profile.avatar else None
            } if self.related_user else None,
            'related_post': {
                'id': self.related_post.id,
                'text': self.related_post.text[:50] + '...' if len(self.related_post.text) > 50 else self.related_post.text
            } if self.related_post else None
        }
        
        async_to_sync(channel_layer.group_send)(
            f'notifications_{self.user.id}',
            notification_data
        )
    
    @classmethod
    def cleanup_old_notifications(cls):
        """Clean up notifications older than 7 days"""
        cutoff_date = timezone.now() - timedelta(days=7)
        cls.objects.filter(created_at__lt=cutoff_date).delete()
    
    def mark_as_read(self):
        """Mark notification as read"""
        if not self.is_read:
            self.is_read = True
            self.save()
    
    @classmethod
    def mark_all_as_read(cls, user):
        """Mark all notifications as read for a user"""
        cls.objects.filter(user=user, is_read=False).update(is_read=True)
    
    @classmethod
    def get_unread_count(cls, user):
        """Get count of unread notifications for a user"""
        return cls.objects.filter(user=user, is_read=False).count()
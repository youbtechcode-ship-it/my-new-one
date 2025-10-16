from django.db import models
from django.conf import settings
from django.utils import timezone


class Notification(models.Model):
    """User notifications for various activities"""
    NOTIFICATION_TYPES = [
        ('like', 'Like'),
        ('comment', 'Comment'),
        ('follow', 'Follow'),
        ('message', 'Message'),
        ('xp_update', 'XP Update'),
        ('level_up', 'Level Up'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=100)
    message = models.CharField(max_length=200)
    
    # Optional references to related objects
    from_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True, 
        related_name='sent_notifications'
    )
    post = models.ForeignKey('posts.Post', on_delete=models.CASCADE, null=True, blank=True)
    comment = models.ForeignKey('posts.Comment', on_delete=models.CASCADE, null=True, blank=True)
    message_obj = models.ForeignKey('messaging.Message', on_delete=models.CASCADE, null=True, blank=True)
    
    # Status
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['is_read']),
            models.Index(fields=['notification_type']),
        ]
    
    def __str__(self):
        return f"{self.user.username}: {self.title}"
    
    def mark_as_read(self):
        """Mark notification as read"""
        self.is_read = True
        self.save()
    
    @classmethod
    def create_like_notification(cls, post, from_user):
        """Create a like notification"""
        if post.user != from_user:  # Don't notify self
            return cls.objects.create(
                user=post.user,
                notification_type='like',
                title='New Like',
                message=f"{from_user.username} liked your post",
                from_user=from_user,
                post=post
            )
    
    @classmethod
    def create_comment_notification(cls, comment):
        """Create a comment notification"""
        if comment.post.user != comment.user:  # Don't notify self
            return cls.objects.create(
                user=comment.post.user,
                notification_type='comment',
                title='New Comment',
                message=f"{comment.user.username} commented on your post",
                from_user=comment.user,
                post=comment.post,
                comment=comment
            )
    
    @classmethod
    def create_follow_notification(cls, follow):
        """Create a follow notification"""
        return cls.objects.create(
            user=follow.following,
            notification_type='follow',
            title='New Follower',
            message=f"{follow.follower.username} started following you",
            from_user=follow.follower
        )
    
    @classmethod
    def create_message_notification(cls, message):
        """Create a message notification"""
        other_participant = message.chat.get_other_participant(message.sender)
        if other_participant:
            return cls.objects.create(
                user=other_participant,
                notification_type='message',
                title='New Message',
                message=f"{message.sender.username} sent you a message",
                from_user=message.sender,
                message_obj=message
            )
    
    @classmethod
    def create_xp_notification(cls, user, xp_gained, action):
        """Create an XP notification"""
        return cls.objects.create(
            user=user,
            notification_type='xp_update',
            title='XP Earned',
            message=f"+{xp_gained} XP for {action}",
        )
    
    @classmethod
    def create_level_up_notification(cls, user, new_level):
        """Create a level up notification"""
        return cls.objects.create(
            user=user,
            notification_type='level_up',
            title='Level Up!',
            message=f"Congratulations! You reached level {new_level}!",
        )
    
    @classmethod
    def cleanup_old_notifications(cls, days=7):
        """Delete notifications older than specified days"""
        cutoff_date = timezone.now() - timezone.timedelta(days=days)
        return cls.objects.filter(created_at__lt=cutoff_date).delete()

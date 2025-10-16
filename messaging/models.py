from django.db import models
from django.conf import settings
from django.utils import timezone


class Chat(models.Model):
    """Chat conversation between two users"""
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='chats')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['created_at']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        participants = list(self.participants.all())
        if len(participants) == 2:
            return f"Chat between {participants[0].username} and {participants[1].username}"
        return f"Chat with {len(participants)} participants"
    
    def get_other_participant(self, user):
        """Get the other participant in the chat"""
        return self.participants.exclude(id=user.id).first()
    
    def get_last_message(self):
        """Get the last message in this chat"""
        return self.messages.order_by('-created_at').first()
    
    def get_unread_count(self, user):
        """Get unread message count for a user"""
        return self.messages.filter(
            sender__ne=user,
            is_read=False
        ).count()


class Message(models.Model):
    """Individual messages in chats"""
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages')
    text = models.CharField(max_length=500)
    is_read = models.BooleanField(default=False)
    is_delivered = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['chat', 'created_at']),
            models.Index(fields=['sender']),
            models.Index(fields=['is_read']),
        ]
    
    def __str__(self):
        return f"{self.sender.username}: {self.text[:30]}..."
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Add XP to sender
        leveled_up = self.sender.add_xp(1)  # +1 XP for sending message
        self.sender.save()
        return leveled_up
    
    def mark_as_read(self):
        """Mark message as read"""
        self.is_read = True
        self.save()
    
    def mark_as_delivered(self):
        """Mark message as delivered"""
        self.is_delivered = True
        self.save()


class TypingIndicator(models.Model):
    """Track typing indicators in chats"""
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='typing_indicators')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='typing_indicators')
    is_typing = models.BooleanField(default=False)
    last_activity = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('chat', 'user')
        indexes = [
            models.Index(fields=['chat']),
            models.Index(fields=['user']),
        ]
    
    def __str__(self):
        return f"{self.user.username} typing in {self.chat.id}"
    
    def is_active(self):
        """Check if typing indicator is still active (within last 3 seconds)"""
        from django.utils import timezone
        return (timezone.now() - self.last_activity).seconds < 3

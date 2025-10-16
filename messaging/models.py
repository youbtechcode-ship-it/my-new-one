from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


class Conversation(models.Model):
    participants = models.ManyToManyField(User, related_name='conversations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-updated_at']
    
    def get_other_participant(self, user):
        """Get the other participant in a 1-on-1 conversation"""
        return self.participants.exclude(id=user.id).first()
    
    def get_last_message(self):
        """Get the most recent message in this conversation"""
        return self.messages.first()


class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    text = models.TextField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        # Check daily message limit
        from accounts.models import Analytics
        analytics, created = Analytics.objects.get_or_create(user=self.sender)
        analytics.reset_daily_counters()
        
        if analytics.messages_today >= 50:
            raise ValueError("Daily message limit reached (50 messages per day)")
        
        # Check active chat partners limit
        if not self.pk:  # New message
            active_conversations = Conversation.objects.filter(
                participants=self.sender,
                messages__created_at__gte=timezone.now() - timedelta(days=1)
            ).distinct().count()
            
            if active_conversations >= 10:
                raise ValueError("Maximum active chat partners reached (10)")
        
        super().save(*args, **kwargs)
        
        # Update conversation timestamp
        self.conversation.updated_at = self.created_at
        self.conversation.save()
        
        # Award XP
        from accounts.xp_system import award_xp
        award_xp(self.sender, 'message')
        
        # Increment daily counter
        analytics.increment_action('messages')
        
        # Create notification for recipient
        recipient = self.conversation.get_other_participant(self.sender)
        if recipient:
            from notifications.models import Notification
            Notification.objects.create(
                user=recipient,
                type='message',
                message=f'New message from {self.sender.username}',
                related_user=self.sender
            )
        
        # Auto-delete old messages (48 hours)
        cutoff_time = timezone.now() - timedelta(hours=48)
        Message.objects.filter(
            conversation=self.conversation,
            created_at__lt=cutoff_time
        ).delete()
    
    def mark_as_read(self, user):
        """Mark message as read by the recipient"""
        if self.sender != user and not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save()


class TypingIndicator(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='typing_indicators')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    is_typing = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['conversation', 'user']
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        
        # Auto-clear typing indicator after 5 seconds of inactivity
        if self.is_typing:
            from django.core.cache import cache
            cache.set(f'typing_{self.conversation.id}_{self.user.id}', True, timeout=5)
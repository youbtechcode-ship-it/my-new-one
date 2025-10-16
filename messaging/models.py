from django.db import models
from django.contrib.auth.models import User


class Chat(models.Model):
    user_a = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chats_a')
    user_b = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chats_b')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user_a', 'user_b')


class Message(models.Model):
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    text = models.CharField(max_length=1000)
    seen = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

# Create your models here.

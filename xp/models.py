from django.db import models
from django.conf import settings


class XPLog(models.Model):
    ACTION_CHOICES = [
        ("post", "New Post"),
        ("like", "Like"),
        ("like_received", "Receive Like"),
        ("message", "Message Sent"),
        ("profile_update", "Profile Update"),
        ("daily_login", "Daily Login"),
        ("comment", "Comment"),
        ("gain_follower", "Gain Follower"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    action = models.CharField(max_length=32, choices=ACTION_CHOICES)
    amount = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["user", "action", "created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.user_id}:{self.action}+{self.amount}"

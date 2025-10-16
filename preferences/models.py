from django.db import models
from django.conf import settings


class Preference(models.Model):
    THEME_CHOICES = [
        ("dark", "Dark"),
        ("light", "Light"),
        ("amoled", "AMOLED"),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='preference')
    theme = models.CharField(max_length=12, choices=THEME_CHOICES, default='dark')
    accent = models.CharField(max_length=7, default='#00BFFF')
    privacy = models.CharField(max_length=12, default='public')
    created_at = models.DateTimeField(auto_now_add=True)

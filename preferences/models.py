from django.db import models
from django.contrib.auth.models import User


class Settings(models.Model):
    THEME_DARK = 'dark'
    THEME_LIGHT = 'light'
    THEME_AMOLED = 'amoled'
    THEMES = [
        (THEME_DARK, 'Dark'),
        (THEME_LIGHT, 'Light'),
        (THEME_AMOLED, 'AMOLED'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='settings')
    theme = models.CharField(max_length=12, choices=THEMES, default=THEME_DARK)
    accent = models.CharField(max_length=7, default='#00BFFF')
    is_private = models.BooleanField(default=False)

# Create your models here.

from django.db import models
from django.contrib.auth.models import User


def avatar_upload_path(instance: "Profile", filename: str) -> str:
    return f"avatars/{instance.user_id}/{filename}"


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    name = models.CharField(max_length=80, blank=True)
    bio = models.CharField(max_length=120, blank=True)
    avatar = models.ImageField(upload_to=avatar_upload_path, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    xp = models.PositiveIntegerField(default=0)
    level = models.PositiveIntegerField(default=0)

    def __str__(self) -> str:
        return self.user.username

# Create your models here.

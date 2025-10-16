from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    email = models.EmailField(unique=True)
    xp = models.PositiveIntegerField(default=0)
    level = models.PositiveIntegerField(default=0)
    last_activity = models.DateTimeField(null=True, blank=True)
    device_count = models.PositiveSmallIntegerField(default=0)
    failed_logins = models.PositiveSmallIntegerField(default=0)
    lock_until = models.DateTimeField(null=True, blank=True)

    REQUIRED_FIELDS = ["email"]

    def __str__(self) -> str:
        return self.username or self.email

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from PIL import Image
import os
import json


class User(AbstractUser):
    email = models.EmailField(unique=True)
    xp = models.IntegerField(default=0)
    level = models.IntegerField(default=1)
    failed_login_attempts = models.IntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    last_activity = models.DateTimeField(default=timezone.now)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    def save(self, *args, **kwargs):
        # Calculate level based on XP
        self.level = max(1, int((self.xp / 50) ** 0.5))
        super().save(*args, **kwargs)
    
    def is_locked(self):
        if self.locked_until and self.locked_until > timezone.now():
            return True
        return False
    
    def lock_account(self):
        self.locked_until = timezone.now() + timezone.timedelta(minutes=10)
        self.save()
    
    def unlock_account(self):
        self.failed_login_attempts = 0
        self.locked_until = None
        self.save()


class UserDevice(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='devices')
    device_id = models.CharField(max_length=255)
    device_name = models.CharField(max_length=100)
    last_used = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ['user', 'device_id']
    
    def save(self, *args, **kwargs):
        # Limit to 2 devices per user
        if not self.pk:
            user_devices = UserDevice.objects.filter(user=self.user, is_active=True).count()
            if user_devices >= 2:
                # Deactivate oldest device
                oldest = UserDevice.objects.filter(user=self.user, is_active=True).order_by('last_used').first()
                if oldest:
                    oldest.is_active = False
                    oldest.save()
        super().save(*args, **kwargs)


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.CharField(max_length=120, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    is_private = models.BooleanField(default=False)
    followers_count = models.IntegerField(default=0)
    following_count = models.IntegerField(default=0)
    posts_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    profile_updates_today = models.IntegerField(default=0)
    last_profile_update = models.DateField(null=True, blank=True)
    
    def save(self, *args, **kwargs):
        # Compress avatar image
        if self.avatar:
            # Check file size (100KB limit)
            if self.avatar.size > 102400:  # 100KB
                raise ValueError("Avatar must be less than 100KB")
        
        super().save(*args, **kwargs)
        
        # Compress image after saving
        if self.avatar:
            img_path = self.avatar.path
            if os.path.exists(img_path):
                with Image.open(img_path) as img:
                    # Convert to RGB if necessary
                    if img.mode in ("RGBA", "P"):
                        img = img.convert("RGB")
                    
                    # Resize if too large
                    if img.width > 400 or img.height > 400:
                        img.thumbnail((400, 400), Image.Resampling.LANCZOS)
                    
                    # Save with compression
                    img.save(img_path, "JPEG", quality=85, optimize=True)
    
    def can_update_profile(self):
        today = timezone.now().date()
        if self.last_profile_update != today:
            self.profile_updates_today = 0
            self.last_profile_update = today
            self.save()
        return self.profile_updates_today < 2


class UserSettings(models.Model):
    THEME_CHOICES = [
        ('dark', 'Dark'),
        ('light', 'Light'),
        ('amoled', 'AMOLED'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='settings')
    theme = models.CharField(max_length=10, choices=THEME_CHOICES, default='dark')
    accent_color = models.CharField(max_length=7, default='#00BFFF')  # Sky blue
    notifications_enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Follow(models.Model):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following')
    followed = models.ForeignKey(User, on_delete=models.CASCADE, related_name='followers')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['follower', 'followed']
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update follower counts
        self.follower.profile.following_count = Follow.objects.filter(follower=self.follower).count()
        self.followed.profile.followers_count = Follow.objects.filter(followed=self.followed).count()
        self.follower.profile.save()
        self.followed.profile.save()
    
    def delete(self, *args, **kwargs):
        follower = self.follower
        followed = self.followed
        super().delete(*args, **kwargs)
        # Update follower counts
        follower.profile.following_count = Follow.objects.filter(follower=follower).count()
        followed.profile.followers_count = Follow.objects.filter(followed=followed).count()
        follower.profile.save()
        followed.profile.save()


class XPLog(models.Model):
    ACTION_CHOICES = [
        ('post', 'New Post'),
        ('like', 'Like'),
        ('receive_like', 'Receive Like'),
        ('message', 'Message Sent'),
        ('profile_update', 'Profile Update'),
        ('daily_login', 'Daily Login'),
        ('comment', 'Comment'),
        ('gain_follower', 'Gain Follower'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='xp_logs')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    xp_gained = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']


class Analytics(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='analytics')
    weekly_xp = models.JSONField(default=dict)  # Store weekly XP data
    posts_today = models.IntegerField(default=0)
    likes_today = models.IntegerField(default=0)
    messages_today = models.IntegerField(default=0)
    comments_today = models.IntegerField(default=0)
    searches_today = models.IntegerField(default=0)
    last_daily_reset = models.DateField(default=timezone.now)
    total_xp_today = models.IntegerField(default=0)
    
    def reset_daily_counters(self):
        today = timezone.now().date()
        if self.last_daily_reset < today:
            self.posts_today = 0
            self.likes_today = 0
            self.messages_today = 0
            self.comments_today = 0
            self.searches_today = 0
            self.total_xp_today = 0
            self.last_daily_reset = today
            self.save()
    
    def can_perform_action(self, action, limit):
        self.reset_daily_counters()
        current_count = getattr(self, f"{action}_today", 0)
        return current_count < limit
    
    def increment_action(self, action):
        self.reset_daily_counters()
        current_count = getattr(self, f"{action}_today", 0)
        setattr(self, f"{action}_today", current_count + 1)
        self.save()
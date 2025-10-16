from django.db import models
from django.conf import settings
from PIL import Image
import os


def user_avatar_path(instance, filename):
    """Generate path for user avatar"""
    ext = filename.split('.')[-1]
    filename = f"{instance.user.id}_avatar.{ext}"
    return os.path.join('avatars', filename)


class Profile(models.Model):
    """User profile with additional information"""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    bio = models.CharField(max_length=120, blank=True)
    avatar = models.ImageField(upload_to=user_avatar_path, blank=True, null=True)
    followers_count = models.IntegerField(default=0)
    following_count = models.IntegerField(default=0)
    posts_count = models.IntegerField(default=0)
    
    # Analytics
    weekly_xp = models.JSONField(default=list)  # Store last 7 days XP
    total_likes_received = models.IntegerField(default=0)
    total_comments_received = models.IntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_profile_update = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    def save(self, *args, **kwargs):
        # Compress avatar if it exists
        if self.avatar:
            self.compress_avatar()
        super().save(*args, **kwargs)
    
    def compress_avatar(self):
        """Compress avatar image to reduce file size"""
        if self.avatar:
            img = Image.open(self.avatar.path)
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            
            # Resize to max 200x200
            img.thumbnail((200, 200), Image.Resampling.LANCZOS)
            
            # Save with quality optimization
            img.save(self.avatar.path, "JPEG", quality=85, optimize=True)
    
    def can_update_profile(self):
        """Check if user can update profile (max 2 times per day)"""
        from django.utils import timezone
        today = timezone.now().date()
        if self.last_profile_update:
            return self.last_profile_update.date() != today or self.get_daily_updates() < 2
        return True
    
    def get_daily_updates(self):
        """Get number of profile updates today"""
        from django.utils import timezone
        today = timezone.now().date()
        if self.last_profile_update and self.last_profile_update.date() == today:
            return 1  # This is a simplified version
        return 0
    
    def update_weekly_xp(self, xp_gained):
        """Update weekly XP tracking"""
        from django.utils import timezone
        today = timezone.now().date()
        
        if not self.weekly_xp:
            self.weekly_xp = [0] * 7
        
        # Get day of week (0 = Monday, 6 = Sunday)
        day_of_week = today.weekday()
        self.weekly_xp[day_of_week] += xp_gained
        
        # Keep only last 7 days
        if len(self.weekly_xp) > 7:
            self.weekly_xp = self.weekly_xp[-7:]
        
        self.save()


class Follow(models.Model):
    """Follow relationship between users"""
    follower = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='following')
    following = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='followers')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('follower', 'following')
        indexes = [
            models.Index(fields=['follower']),
            models.Index(fields=['following']),
        ]
    
    def __str__(self):
        return f"{self.follower.username} follows {self.following.username}"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update follower counts
        self.follower.profile.following_count = self.follower.following.count()
        self.follower.profile.save()
        self.following.profile.followers_count = self.following.followers.count()
        self.following.profile.save()
    
    def delete(self, *args, **kwargs):
        super().delete(*args, **kwargs)
        # Update follower counts
        self.follower.profile.following_count = self.follower.following.count()
        self.follower.profile.save()
        self.following.profile.followers_count = self.following.followers.count()
        self.following.profile.save()

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from PIL import Image
import io
import os
import math
from django.core.files.uploadedfile import InMemoryUploadedFile


class User(AbstractUser):
    """Extended user model with XP and device tracking"""
    email = models.EmailField(unique=True)
    xp = models.IntegerField(default=0)
    level = models.IntegerField(default=0)
    devices = models.JSONField(default=list)  # Store device tokens/sessions
    last_activity = models.DateTimeField(auto_now=True)
    failed_login_attempts = models.IntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    def update_level(self):
        """Calculate level based on XP: level = floor(sqrt(XP / 50))"""
        self.level = math.floor(math.sqrt(self.xp / 50))
        self.save()
    
    def add_xp(self, amount):
        """Add XP and update level"""
        self.xp += amount
        self.update_level()
    
    class Meta:
        db_table = 'users'


class Profile(models.Model):
    """User profile with bio and avatar"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.CharField(max_length=120, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    is_public = models.BooleanField(default=True)
    followers = models.ManyToManyField('self', symmetrical=False, related_name='following')
    edit_count_today = models.IntegerField(default=0)
    last_edit_date = models.DateField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def save(self, *args, **kwargs):
        """Compress avatar before saving"""
        if self.avatar:
            img = Image.open(self.avatar)
            
            # Convert to RGB if needed
            if img.mode in ('RGBA', 'P'):
                img = img.convert('RGB')
            
            # Resize if too large
            max_size = (400, 400)
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # Save compressed image
            output = io.BytesIO()
            img.save(output, format='JPEG', quality=85)
            output.seek(0)
            
            # Update file
            filename = os.path.basename(self.avatar.name)
            self.avatar = InMemoryUploadedFile(
                output, 'ImageField', filename,
                'image/jpeg', output.getbuffer().nbytes, None
            )
        
        super().save(*args, **kwargs)
    
    class Meta:
        db_table = 'profiles'


class Post(models.Model):
    """User posts with text and optional image"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    text = models.CharField(max_length=200)
    image = models.ImageField(upload_to='posts/', null=True, blank=True)
    likes_count = models.IntegerField(default=0)
    comments_count = models.IntegerField(default=0)
    shares_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def save(self, *args, **kwargs):
        """Compress image before saving"""
        if self.image:
            img = Image.open(self.image)
            
            if img.mode in ('RGBA', 'P'):
                img = img.convert('RGB')
            
            # Resize for posts
            max_size = (800, 800)
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            output = io.BytesIO()
            img.save(output, format='JPEG', quality=80)
            output.seek(0)
            
            filename = os.path.basename(self.image.name)
            self.image = InMemoryUploadedFile(
                output, 'ImageField', filename,
                'image/jpeg', output.getbuffer().nbytes, None
            )
        
        super().save(*args, **kwargs)
    
    class Meta:
        db_table = 'posts'
        ordering = ['-created_at']


class Like(models.Model):
    """Post likes"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='likes')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='post_likes')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'likes'
        unique_together = ['user', 'post']


class Comment(models.Model):
    """Post comments"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='post_comments')
    text = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'comments'
        ordering = ['-created_at']


class Message(models.Model):
    """Private messages between users"""
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    text = models.CharField(max_length=500)
    is_seen = models.BooleanField(default=False)
    is_delivered = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    
    def save(self, *args, **kwargs):
        """Set expiry to 48 hours"""
        if not self.expires_at:
            self.expires_at = timezone.now() + timezone.timedelta(hours=48)
        super().save(*args, **kwargs)
    
    class Meta:
        db_table = 'messages'
        ordering = ['-created_at']


class Notification(models.Model):
    """User notifications"""
    NOTIFICATION_TYPES = [
        ('like', 'Like'),
        ('comment', 'Comment'),
        ('follow', 'Follow'),
        ('message', 'Message'),
        ('xp', 'XP Update'),
        ('level', 'Level Up'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    from_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_notifications', null=True, blank=True)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, null=True, blank=True)
    message = models.CharField(max_length=200)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    
    def save(self, *args, **kwargs):
        """Set expiry to 7 days"""
        if not self.expires_at:
            self.expires_at = timezone.now() + timezone.timedelta(days=7)
        super().save(*args, **kwargs)
    
    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']


class Ad(models.Model):
    """Dynamic ads"""
    title = models.CharField(max_length=50)
    caption = models.CharField(max_length=150)
    image = models.ImageField(upload_to='ads/')
    link = models.URLField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def save(self, *args, **kwargs):
        """Compress ad image"""
        if self.image:
            img = Image.open(self.image)
            
            if img.mode in ('RGBA', 'P'):
                img = img.convert('RGB')
            
            max_size = (600, 400)
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            output = io.BytesIO()
            img.save(output, format='JPEG', quality=75)
            output.seek(0)
            
            filename = os.path.basename(self.image.name)
            self.image = InMemoryUploadedFile(
                output, 'ImageField', filename,
                'image/jpeg', output.getbuffer().nbytes, None
            )
        
        super().save(*args, **kwargs)
    
    class Meta:
        db_table = 'ads'


class AdClick(models.Model):
    """Track ad clicks"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ad_clicks')
    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name='clicks')
    clicked_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'ad_clicks'


class XPLog(models.Model):
    """XP transaction log"""
    ACTION_TYPES = [
        ('post', 'New Post'),
        ('like', 'Like'),
        ('receive_like', 'Receive Like'),
        ('message', 'Message Sent'),
        ('profile_update', 'Profile Update'),
        ('daily_login', 'Daily Login'),
        ('comment', 'Comment'),
        ('follower', 'Gain Follower'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='xp_logs')
    action = models.CharField(max_length=20, choices=ACTION_TYPES)
    xp_amount = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'xp_logs'
        ordering = ['-created_at']


class Analytics(models.Model):
    """Weekly XP analytics"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='analytics')
    week_start = models.DateField()
    weekly_xp = models.JSONField(default=dict)  # {day: xp_amount}
    total_weekly_xp = models.IntegerField(default=0)
    
    class Meta:
        db_table = 'analytics'
        unique_together = ['user', 'week_start']


class Settings(models.Model):
    """User settings"""
    THEME_CHOICES = [
        ('dark', 'Dark'),
        ('light', 'Light'),
        ('amoled', 'AMOLED'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='settings')
    theme = models.CharField(max_length=10, choices=THEME_CHOICES, default='dark')
    accent_color = models.CharField(max_length=7, default='#00BFFF')  # Sky blue
    
    class Meta:
        db_table = 'settings'


class RateLimit(models.Model):
    """Rate limiting tracker"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rate_limits')
    action = models.CharField(max_length=50)
    count = models.IntegerField(default=0)
    date = models.DateField(auto_now_add=True)
    
    class Meta:
        db_table = 'rate_limits'
        unique_together = ['user', 'action', 'date']

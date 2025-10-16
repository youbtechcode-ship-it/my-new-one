from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
import uuid


class User(AbstractUser):
    """Custom User model with additional fields for YouBGram"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=30, unique=True)
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    
    # XP and Level system
    xp = models.IntegerField(default=0)
    level = models.IntegerField(default=0)
    
    # Device management
    device_count = models.IntegerField(default=0)
    max_devices = models.IntegerField(default=2)
    
    # Security
    failed_login_attempts = models.IntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_activity = models.DateTimeField(default=timezone.now)
    
    # Settings
    is_private = models.BooleanField(default=False)
    theme = models.CharField(max_length=10, default='dark', choices=[
        ('dark', 'Dark'),
        ('light', 'Light'),
        ('amoled', 'AMOLED'),
    ])
    accent_color = models.CharField(max_length=7, default='#00BFFF')
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']
    
    def __str__(self):
        return self.username
    
    def calculate_level(self):
        """Calculate user level based on XP"""
        import math
        self.level = math.floor(math.sqrt(self.xp / 50))
        return self.level
    
    def add_xp(self, amount):
        """Add XP and update level"""
        self.xp += amount
        old_level = self.level
        self.calculate_level()
        return self.level > old_level  # Return True if leveled up
    
    def is_locked(self):
        """Check if account is locked due to failed login attempts"""
        if self.locked_until and timezone.now() < self.locked_until:
            return True
        return False
    
    def lock_account(self, minutes=10):
        """Lock account for specified minutes"""
        self.locked_until = timezone.now() + timezone.timedelta(minutes=minutes)
        self.save()
    
    def unlock_account(self):
        """Unlock account and reset failed attempts"""
        self.locked_until = None
        self.failed_login_attempts = 0
        self.save()
    
    def can_create_post(self):
        """Check if user can create a new post today"""
        from posts.models import Post
        today = timezone.now().date()
        today_posts = Post.objects.filter(user=self, created_at__date=today).count()
        return today_posts < 2  # Max 2 posts per day
    
    def can_send_message(self):
        """Check if user can send messages today"""
        from messaging.models import Message
        today = timezone.now().date()
        today_messages = Message.objects.filter(sender=self, created_at__date=today).count()
        return today_messages < 50  # Max 50 messages per day


class UserSession(models.Model):
    """Track user sessions for device management"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sessions')
    session_key = models.CharField(max_length=40, unique=True)
    device_info = models.JSONField(default=dict)
    ip_address = models.GenericIPAddressField()
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.device_info.get('browser', 'Unknown')}"

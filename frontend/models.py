from django.db import models
from django.conf import settings


class UserSettings(models.Model):
    """User-specific frontend settings and preferences"""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='frontend_settings')
    
    # Theme settings
    theme = models.CharField(max_length=10, default='dark', choices=[
        ('dark', 'Dark'),
        ('light', 'Light'),
        ('amoled', 'AMOLED'),
    ])
    accent_color = models.CharField(max_length=7, default='#00BFFF')
    
    # Feed settings
    posts_per_page = models.IntegerField(default=20)
    auto_refresh = models.BooleanField(default=True)
    show_animations = models.BooleanField(default=True)
    
    # Notification settings
    push_notifications = models.BooleanField(default=True)
    email_notifications = models.BooleanField(default=False)
    sound_notifications = models.BooleanField(default=True)
    
    # Privacy settings
    show_online_status = models.BooleanField(default=True)
    allow_direct_messages = models.BooleanField(default=True)
    show_last_seen = models.BooleanField(default=True)
    
    # Cache settings
    cache_feed = models.BooleanField(default=True)
    cache_images = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username}'s Settings"


class FeedCache(models.Model):
    """Cache for user feed data"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='feed_caches')
    cache_key = models.CharField(max_length=100, unique=True)
    data = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    
    class Meta:
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['expires_at']),
        ]
    
    def __str__(self):
        return f"Feed cache for {self.user.username}"
    
    def is_expired(self):
        """Check if cache is expired"""
        from django.utils import timezone
        return timezone.now() > self.expires_at
    
    @classmethod
    def cleanup_expired(cls):
        """Remove expired cache entries"""
        from django.utils import timezone
        return cls.objects.filter(expires_at__lt=timezone.now()).delete()


class SearchHistory(models.Model):
    """User search history for suggestions"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='search_history')
    query = models.CharField(max_length=100)
    search_type = models.CharField(max_length=20, choices=[
        ('user', 'User'),
        ('post', 'Post'),
        ('hashtag', 'Hashtag'),
    ])
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['query']),
        ]
    
    def __str__(self):
        return f"{self.user.username} searched: {self.query}"
    
    @classmethod
    def get_suggestions(cls, user, query, limit=5):
        """Get search suggestions for user"""
        return cls.objects.filter(
            user=user,
            query__icontains=query
        ).values_list('query', flat=True).distinct()[:limit]
    
    @classmethod
    def cleanup_old_searches(cls, days=30):
        """Remove old search history"""
        from django.utils import timezone
        from datetime import timedelta
        cutoff_date = timezone.now() - timedelta(days=days)
        return cls.objects.filter(created_at__lt=cutoff_date).delete()

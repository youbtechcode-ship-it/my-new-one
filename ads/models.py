from django.db import models
from django.utils import timezone
from PIL import Image
import os


def ad_image_path(instance, filename):
    """Generate path for ad images"""
    ext = filename.split('.')[-1]
    filename = f"ad_{instance.id}_{timezone.now().timestamp()}.{ext}"
    return os.path.join('ads', filename)


class Ad(models.Model):
    """Dynamic advertisements to be injected into feed"""
    title = models.CharField(max_length=50)
    caption = models.CharField(max_length=150)
    image = models.ImageField(upload_to=ad_image_path)
    link = models.URLField()
    
    # Targeting and display
    is_active = models.BooleanField(default=True)
    priority = models.IntegerField(default=1)  # Higher number = higher priority
    
    # Analytics
    impressions = models.IntegerField(default=0)
    clicks = models.IntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-priority', '-created_at']
        indexes = [
            models.Index(fields=['is_active']),
            models.Index(fields=['priority']),
            models.Index(fields=['expires_at']),
        ]
    
    def __str__(self):
        return f"Ad: {self.title}"
    
    def save(self, *args, **kwargs):
        # Compress image if it exists
        if self.image:
            self.compress_image()
        super().save(*args, **kwargs)
    
    def compress_image(self):
        """Compress ad image to reduce file size"""
        if self.image:
            img = Image.open(self.image.path)
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            
            # Resize to max 400x400
            img.thumbnail((400, 400), Image.Resampling.LANCZOS)
            
            # Save with quality optimization
            img.save(self.image.path, "JPEG", quality=85, optimize=True)
    
    def is_valid(self):
        """Check if ad is currently valid"""
        if not self.is_active:
            return False
        
        if self.expires_at and timezone.now() > self.expires_at:
            return False
        
        return True
    
    def record_impression(self):
        """Record an impression"""
        self.impressions += 1
        self.save(update_fields=['impressions'])
    
    def record_click(self):
        """Record a click"""
        self.clicks += 1
        self.save(update_fields=['clicks'])
    
    @classmethod
    def get_active_ads(cls):
        """Get all currently active ads"""
        return cls.objects.filter(
            is_active=True,
            expires_at__isnull=True
        ) | cls.objects.filter(
            is_active=True,
            expires_at__gt=timezone.now()
        )
    
    @classmethod
    def get_random_ad(cls):
        """Get a random active ad"""
        active_ads = cls.get_active_ads()
        if active_ads.exists():
            return active_ads.order_by('?').first()
        return None


class AdClick(models.Model):
    """Track ad clicks by users"""
    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name='ad_clicks')
    user = models.ForeignKey('authentication.User', on_delete=models.CASCADE, related_name='ad_clicks')
    clicked_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField()
    
    class Meta:
        unique_together = ['ad', 'user', 'clicked_at']
        indexes = [
            models.Index(fields=['ad']),
            models.Index(fields=['user']),
            models.Index(fields=['clicked_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username} clicked {self.ad.title}"
    
    @classmethod
    def can_click_ad(cls, user, ad):
        """Check if user can click this ad (cooldown period)"""
        from datetime import timedelta
        cooldown_hours = 12
        
        last_click = cls.objects.filter(
            user=user,
            ad=ad,
            clicked_at__gte=timezone.now() - timedelta(hours=cooldown_hours)
        ).first()
        
        return last_click is None
    
    @classmethod
    def record_click(cls, user, ad, ip_address):
        """Record an ad click"""
        if cls.can_click_ad(user, ad):
            click = cls.objects.create(
                ad=ad,
                user=user,
                ip_address=ip_address
            )
            ad.record_click()
            return click
        return None

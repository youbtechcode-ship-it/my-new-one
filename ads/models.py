from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from PIL import Image
import os

User = get_user_model()


class Ad(models.Model):
    title = models.CharField(max_length=50)
    caption = models.CharField(max_length=150)
    image = models.ImageField(upload_to='ads/')
    link = models.URLField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Analytics
    impressions = models.IntegerField(default=0)
    clicks = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        # Compress image if present
        if self.image:
            # Check file size (150KB limit)
            if self.image.size > 153600:  # 150KB
                raise ValueError("Ad image must be less than 150KB")
        
        super().save(*args, **kwargs)
        
        # Compress image after saving
        if self.image:
            img_path = self.image.path
            if os.path.exists(img_path):
                with Image.open(img_path) as img:
                    # Convert to RGB if necessary
                    if img.mode in ("RGBA", "P"):
                        img = img.convert("RGB")
                    
                    # Resize if too large
                    if img.width > 600 or img.height > 600:
                        img.thumbnail((600, 600), Image.Resampling.LANCZOS)
                    
                    # Save with compression
                    img.save(img_path, "JPEG", quality=85, optimize=True)
    
    def delete(self, *args, **kwargs):
        # Delete image file
        if self.image:
            if os.path.isfile(self.image.path):
                os.remove(self.image.path)
        
        super().delete(*args, **kwargs)
    
    def get_ctr(self):
        """Calculate click-through rate"""
        if self.impressions == 0:
            return 0
        return (self.clicks / self.impressions) * 100
    
    def record_impression(self):
        """Record an ad impression"""
        self.impressions += 1
        self.save()
    
    def record_click(self):
        """Record an ad click"""
        self.clicks += 1
        self.save()


class AdClick(models.Model):
    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name='ad_clicks')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ad_clicks')
    clicked_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField()
    
    class Meta:
        unique_together = ['ad', 'user']  # One click per user per ad
    
    def save(self, *args, **kwargs):
        # Check if user already clicked this ad in the last 12 hours
        from datetime import timedelta
        cutoff_time = timezone.now() - timedelta(hours=12)
        
        existing_click = AdClick.objects.filter(
            ad=self.ad,
            user=self.user,
            clicked_at__gte=cutoff_time
        ).exists()
        
        if existing_click:
            raise ValueError("User can only click an ad once per 12 hours")
        
        super().save(*args, **kwargs)
        
        # Record click on the ad
        self.ad.record_click()


class AdImpression(models.Model):
    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name='ad_impressions')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ad_impressions')
    shown_at = models.DateTimeField(auto_now_add=True)
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        
        # Record impression on the ad
        self.ad.record_impression()


class AdCache(models.Model):
    """Cache ads for 24 hours"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='ad_cache')
    cached_ads = models.JSONField(default=list)
    last_updated = models.DateTimeField(auto_now=True)
    
    def is_expired(self):
        """Check if cache is older than 24 hours"""
        from datetime import timedelta
        return timezone.now() - self.last_updated > timedelta(hours=24)
    
    def refresh_cache(self):
        """Refresh the ad cache with active ads"""
        active_ads = Ad.objects.filter(is_active=True).values(
            'id', 'title', 'caption', 'image', 'link'
        )
        
        self.cached_ads = list(active_ads)
        self.save()
    
    def get_ads(self):
        """Get cached ads, refresh if expired"""
        if self.is_expired() or not self.cached_ads:
            self.refresh_cache()
        
        return self.cached_ads
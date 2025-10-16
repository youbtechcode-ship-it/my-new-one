from django.db import models
from django.conf import settings
from django.utils import timezone
from PIL import Image
import os


def post_image_path(instance, filename):
    """Generate path for post images"""
    ext = filename.split('.')[-1]
    filename = f"{instance.user.id}_{instance.id}_{timezone.now().timestamp()}.{ext}"
    return os.path.join('posts', filename)


class Post(models.Model):
    """User posts with text and optional image"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='posts')
    text = models.CharField(max_length=200)
    image = models.ImageField(upload_to=post_image_path, blank=True, null=True)
    
    # Engagement metrics
    likes_count = models.IntegerField(default=0)
    comments_count = models.IntegerField(default=0)
    shares_count = models.IntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username}: {self.text[:50]}..."
    
    def save(self, *args, **kwargs):
        # Compress image if it exists
        if self.image:
            self.compress_image()
        super().save(*args, **kwargs)
    
    def compress_image(self):
        """Compress post image to reduce file size"""
        if self.image:
            img = Image.open(self.image.path)
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            
            # Resize to max 800x800
            img.thumbnail((800, 800), Image.Resampling.LANCZOS)
            
            # Save with quality optimization
            img.save(self.image.path, "JPEG", quality=85, optimize=True)
    
    def can_be_liked_by(self, user):
        """Check if user can like this post"""
        return not self.likes.filter(user=user).exists()
    
    def like(self, user):
        """Like this post"""
        if self.can_be_liked_by(user):
            Like.objects.create(post=self, user=user)
            self.likes_count += 1
            self.save()
            
            # Add XP to post owner
            if self.user != user:
                leveled_up = self.user.add_xp(3)  # +3 XP for receiving a like
                self.user.save()
                return leveled_up
        return False
    
    def unlike(self, user):
        """Unlike this post"""
        like = self.likes.filter(user=user).first()
        if like:
            like.delete()
            self.likes_count -= 1
            self.save()
            return True
        return False


class Like(models.Model):
    """Like relationship between users and posts"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='likes')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'post')
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['post']),
        ]
    
    def __str__(self):
        return f"{self.user.username} likes {self.post.id}"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Add XP to user who liked
        leveled_up = self.user.add_xp(2)  # +2 XP for liking
        self.user.save()
        return leveled_up


class Comment(models.Model):
    """Comments on posts"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comments')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    text = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['post', 'created_at']),
            models.Index(fields=['user']),
        ]
    
    def __str__(self):
        return f"{self.user.username}: {self.text[:30]}..."
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update post comments count
        self.post.comments_count = self.post.comments.count()
        self.post.save()
        
        # Add XP to commenter
        leveled_up = self.user.add_xp(3)  # +3 XP for commenting
        self.user.save()
        
        # Add XP to post owner if different user
        if self.post.user != self.user:
            leveled_up = self.post.user.add_xp(3)  # +3 XP for receiving comment
            self.post.user.save()
        
        return leveled_up
    
    def delete(self, *args, **kwargs):
        super().delete(*args, **kwargs)
        # Update post comments count
        self.post.comments_count = self.post.comments.count()
        self.post.save()


class Share(models.Model):
    """Share relationship between users and posts"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='shares')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='shares')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'post')
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['post']),
        ]
    
    def __str__(self):
        return f"{self.user.username} shared {self.post.id}"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update post shares count
        self.post.shares_count += 1
        self.post.save()
        
        # Add XP to user who shared
        leveled_up = self.user.add_xp(2)  # +2 XP for sharing
        self.user.save()
        return leveled_up

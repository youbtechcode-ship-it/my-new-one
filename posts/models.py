from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from PIL import Image
import os

User = get_user_model()


class Post(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    text = models.CharField(max_length=200)
    image = models.ImageField(upload_to='posts/', null=True, blank=True)
    likes_count = models.IntegerField(default=0)
    comments_count = models.IntegerField(default=0)
    shares_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        # Check post limits
        if not self.pk:  # New post
            from accounts.models import Analytics
            analytics, created = Analytics.objects.get_or_create(user=self.user)
            analytics.reset_daily_counters()
            
            if analytics.posts_today >= 2:
                raise ValueError("Daily post limit reached (2 posts per day)")
            
            # Check total posts limit
            user_posts_count = Post.objects.filter(user=self.user).count()
            if user_posts_count >= 100:
                # Delete oldest post
                oldest_post = Post.objects.filter(user=self.user).order_by('created_at').first()
                if oldest_post:
                    oldest_post.delete()
        
        # Compress image if present
        if self.image:
            # Check file size (300KB limit)
            if self.image.size > 307200:  # 300KB
                raise ValueError("Image must be less than 300KB")
        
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
                    if img.width > 800 or img.height > 800:
                        img.thumbnail((800, 800), Image.Resampling.LANCZOS)
                    
                    # Save with compression
                    img.save(img_path, "JPEG", quality=80, optimize=True)
        
        # Update user's posts count
        if not self.pk:  # New post
            self.user.profile.posts_count = Post.objects.filter(user=self.user).count()
            self.user.profile.save()
            
            # Award XP for new post
            from accounts.xp_system import award_xp
            award_xp(self.user, 'post')
            
            # Increment daily counter
            from accounts.models import Analytics
            analytics, created = Analytics.objects.get_or_create(user=self.user)
            analytics.increment_action('posts')
    
    def delete(self, *args, **kwargs):
        # Delete image file
        if self.image:
            if os.path.isfile(self.image.path):
                os.remove(self.image.path)
        
        super().delete(*args, **kwargs)
        
        # Update user's posts count
        self.user.profile.posts_count = Post.objects.filter(user=self.user).count()
        self.user.profile.save()


class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='likes')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'post']
    
    def save(self, *args, **kwargs):
        # Check daily like limit
        from accounts.models import Analytics
        analytics, created = Analytics.objects.get_or_create(user=self.user)
        analytics.reset_daily_counters()
        
        if analytics.likes_today >= 20:
            raise ValueError("Daily like limit reached (20 likes per day)")
        
        super().save(*args, **kwargs)
        
        # Update post likes count
        self.post.likes_count = Like.objects.filter(post=self.post).count()
        self.post.save()
        
        # Award XP to liker
        from accounts.xp_system import award_xp
        award_xp(self.user, 'like')
        
        # Award XP to post owner (receive like)
        if self.post.user != self.user:
            award_xp(self.post.user, 'receive_like')
        
        # Increment daily counter
        analytics.increment_action('likes')
        
        # Create notification
        if self.post.user != self.user:
            from notifications.models import Notification
            Notification.objects.create(
                user=self.post.user,
                type='like',
                message=f'{self.user.username} liked your post',
                related_user=self.user,
                related_post=self.post
            )
    
    def delete(self, *args, **kwargs):
        post = self.post
        super().delete(*args, **kwargs)
        
        # Update post likes count
        post.likes_count = Like.objects.filter(post=post).count()
        post.save()


class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    text = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        # Check daily comment limit
        from accounts.models import Analytics
        analytics, created = Analytics.objects.get_or_create(user=self.user)
        analytics.reset_daily_counters()
        
        if analytics.comments_today >= 15:
            raise ValueError("Daily comment limit reached (15 comments per day)")
        
        super().save(*args, **kwargs)
        
        # Update post comments count
        self.post.comments_count = Comment.objects.filter(post=self.post).count()
        self.post.save()
        
        # Award XP
        from accounts.xp_system import award_xp
        award_xp(self.user, 'comment')
        
        # Increment daily counter
        analytics.increment_action('comments')
        
        # Create notification
        if self.post.user != self.user:
            from notifications.models import Notification
            Notification.objects.create(
                user=self.post.user,
                type='comment',
                message=f'{self.user.username} commented on your post',
                related_user=self.user,
                related_post=self.post
            )
    
    def delete(self, *args, **kwargs):
        post = self.post
        super().delete(*args, **kwargs)
        
        # Update post comments count
        post.comments_count = Comment.objects.filter(post=post).count()
        post.save()


class Share(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='shares')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='shares')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'post']
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        
        # Update post shares count
        self.post.shares_count = Share.objects.filter(post=self.post).count()
        self.post.save()
        
        # Create notification
        if self.post.user != self.user:
            from notifications.models import Notification
            Notification.objects.create(
                user=self.post.user,
                type='share',
                message=f'{self.user.username} shared your post',
                related_user=self.user,
                related_post=self.post
            )
    
    def delete(self, *args, **kwargs):
        post = self.post
        super().delete(*args, **kwargs)
        
        # Update post shares count
        post.shares_count = Share.objects.filter(post=post).count()
        post.save()


class Hashtag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    posts_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"#{self.name}"


class PostHashtag(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='hashtags')
    hashtag = models.ForeignKey(Hashtag, on_delete=models.CASCADE, related_name='posts')
    
    class Meta:
        unique_together = ['post', 'hashtag']
from io import BytesIO
from PIL import Image
from django.conf import settings
from django.db import models
from django.core.files.base import ContentFile


class Post(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='posts')
    text = models.CharField(max_length=200)
    image = models.ImageField(upload_to='posts/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    like_count = models.PositiveIntegerField(default=0)
    comment_count = models.PositiveIntegerField(default=0)

    def save(self, *args, **kwargs):
        if self.image:
            self.image = self._compress_image(self.image, max_kb=300)
        super().save(*args, **kwargs)

    @staticmethod
    def _compress_image(image_field, max_kb: int = 300):
        img = Image.open(image_field)
        img = img.convert('RGB')
        buffer = BytesIO()
        quality = 85
        img.save(buffer, format='JPEG', optimize=True, quality=quality)
        while buffer.tell() > max_kb * 1024 and quality > 30:
            buffer.seek(0)
            buffer.truncate()
            quality -= 5
            img.save(buffer, format='JPEG', optimize=True, quality=quality)
        buffer.seek(0)
        return ContentFile(buffer.read(), name='post.jpg')


class Like(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'post')


class Comment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    text = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

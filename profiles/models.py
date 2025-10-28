from io import BytesIO
from PIL import Image
from django.conf import settings
from django.db import models
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile

User = get_user_model()


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    name = models.CharField(max_length=80, blank=True)
    bio = models.CharField(max_length=120, blank=True)
    avatar = models.ImageField(upload_to="avatars/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    edits_today = models.PositiveSmallIntegerField(default=0)
    last_edit_date = models.DateField(null=True, blank=True)

    def __str__(self) -> str:
        return self.user.username

    def save(self, *args, **kwargs):
        # reset daily edit counter
        from django.utils import timezone
        today = timezone.now().date()
        if self.last_edit_date != today:
            self.last_edit_date = today
            self.edits_today = 0
        if self.avatar:
            self.avatar = self._compress_image(self.avatar)
        super().save(*args, **kwargs)

    @staticmethod
    def _compress_image(image_field, max_kb: int = 100):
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
        return ContentFile(buffer.read(), name='avatar.jpg')

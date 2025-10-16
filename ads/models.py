from django.db import models


class Ad(models.Model):
    title = models.CharField(max_length=50)
    caption = models.CharField(max_length=150, blank=True)
    image = models.ImageField(upload_to='ads/')
    link = models.URLField()
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return self.title


class AdClick(models.Model):
    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name='clicks')
    user_id = models.IntegerField()  # allow anon or device-based later; for now int id
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['user_id', 'ad', 'created_at'])
        ]

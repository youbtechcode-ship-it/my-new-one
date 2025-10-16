from django.db import models


class Ad(models.Model):
    title = models.CharField(max_length=50)
    caption = models.CharField(max_length=150, blank=True)
    image = models.ImageField(upload_to='ads/')
    link = models.URLField()
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

# Create your models here.

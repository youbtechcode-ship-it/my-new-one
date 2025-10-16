from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User

from profiles.models import Profile
from preferences.models import Settings
from xp.models import Analytics


@receiver(post_save, sender=User)
def create_related_records(sender, instance: User, created: bool, **kwargs):
    if created:
        Profile.objects.get_or_create(user=instance)
        Settings.objects.get_or_create(user=instance)
        Analytics.objects.get_or_create(user=instance)

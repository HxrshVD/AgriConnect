# accounts/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from core.models import CustomUser
from .models import Farmer

@receiver(post_save, sender=CustomUser)
def create_farmer_profile(sender, instance, created, **kwargs):
    if created:
        Farmer.objects.create(user=instance, full_name=instance.username)

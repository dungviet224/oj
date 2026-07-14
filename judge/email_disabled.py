from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver

def auto_activate_user(sender, instance, created, **kwargs):
    if created and not instance.is_active:
        instance.is_active = True
        instance.save(update_fields=['is_active'])

from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User

@receiver(post_save, sender=User)
def set_default_subscription(sender, instance, created, **kwargs):
    if created and not instance.subscription_status:
        instance.subscription_status = User.SUB_FREE
        instance.save(update_fields=['subscription_status'])

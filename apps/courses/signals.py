from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Video
from .tasks import transcode_video

@receiver(post_save, sender=Video)
def enqueue_transcode(sender, instance, created, **kwargs):
    if created and instance.video_file:
        transcode_video.delay(instance.id)

from celery import shared_task
import subprocess
from django.conf import settings
from .models import Video
from pathlib import Path

@shared_task
def transcode_video(video_id):
    video = Video.objects.get(id=video_id)
    input_path = video.video_file.path
    base = Path(input_path).stem
    out480 = Path(settings.MEDIA_ROOT) / 'videos/480p' / f'{base}_480.mp4'
    out720 = Path(settings.MEDIA_ROOT) / 'videos/720p' / f'{base}_720.mp4'
    out1080 = Path(settings.MEDIA_ROOT) / 'videos/1080p' / f'{base}_1080.mp4'
    out480.parent.mkdir(parents=True, exist_ok=True)
    out720.parent.mkdir(parents=True, exist_ok=True)
    out1080.parent.mkdir(parents=True, exist_ok=True)
    cmd = ['ffmpeg','-y','-i',input_path,'-vf','scale=-2:480','-c:v','libx264','-preset','fast','-crf','23','-c:a','aac',str(out480)]
    subprocess.run(cmd, check=False)
    cmd = ['ffmpeg','-y','-i',input_path,'-vf','scale=-2:720','-c:v','libx264','-preset','fast','-crf','22','-c:a','aac',str(out720)]
    subprocess.run(cmd, check=False)
    cmd = ['ffmpeg','-y','-i',input_path,'-vf','scale=-2:1080','-c:v','libx264','-preset','fast','-crf','21','-c:a','aac',str(out1080)]
    subprocess.run(cmd, check=False)
    if out480.exists():
        video.video_480p.name = str(out480.relative_to(settings.MEDIA_ROOT)).replace('\\','/')
    if out720.exists():
        video.video_720p.name = str(out720.relative_to(settings.MEDIA_ROOT)).replace('\\','/')
    if out1080.exists():
        video.video_1080p.name = str(out1080.relative_to(settings.MEDIA_ROOT)).replace('\\','/')
    video.save()

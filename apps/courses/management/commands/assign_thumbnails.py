from django.core.management.base import BaseCommand
from apps.courses.models import Course
import os
from django.conf import settings

class Command(BaseCommand):
    help = 'Assign thumbnails to courses from existing thumbnail files'

    def handle(self, *args, **options):
        # Get all courses without thumbnails
        courses = Course.objects.filter(thumbnail__isnull=True)
        
        # Available thumbnail files
        thumb_files = ['videos/thumbs/Python_Thumbnail.png', 'videos/thumbs/Python_Thumbnail_XH7qEA9.png']
        
        for i, course in enumerate(courses):
            # Assign thumbnails cyclically
            thumb_file = thumb_files[i % len(thumb_files)]
            course.thumbnail = thumb_file
            course.save()
            self.stdout.write(
                self.style.SUCCESS(f'Assigned {thumb_file} to course: {course.title}')
            )
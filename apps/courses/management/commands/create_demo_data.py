from django.core.management.base import BaseCommand
from apps.courses.models import Course, Video, Category
from apps.accounts.models import User
from decimal import Decimal

class Command(BaseCommand):
    help = 'Create demo course data'

    def handle(self, *args, **options):
        # Get instructor user
        try:
            instructor = User.objects.get(email='instructor@example.com')
        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR('Instructor user not found. Please load demo.json first.'))
            return

        # Create categories
        category1, _ = Category.objects.get_or_create(
            name='Programming',
            defaults={'description': 'Programming and software development courses'}
        )
        
        # Create a simple course
        course1, created = Course.objects.get_or_create(
            title='Python for Beginners',
            defaults={
                'description': 'Learn Python programming from scratch.',
                'instructor': instructor,
                'category': category1,
                'price': Decimal('1500.00'),
                'is_published': True
            }
        )
        
        if created:
            self.stdout.write(f'Created course: {course1.title}')
        
        # Create a simple video (without required video_file for now)
        video1, v_created = Video.objects.get_or_create(
            course=course1,
            title='Introduction to Python',
            defaults={
                'order_number': 1,
                'duration': 15,
                'video_file': 'demo.mp4',  # Placeholder
                'description': 'Demo video: Introduction to Python'
            }
        )
        
        if v_created:
            self.stdout.write(f'Created video: {video1.title}')
        
        self.stdout.write(self.style.SUCCESS('Demo data created successfully!'))
        self.stdout.write(f'Total courses: {Course.objects.count()}')
        self.stdout.write(f'Total videos: {Video.objects.count()}')
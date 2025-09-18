#!/usr/bin/env python
import os
import sys
import django

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Configure Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eduplatform.settings')
django.setup()

from apps.courses.models import Course, Video, Category
from apps.accounts.models import User
from decimal import Decimal

def create_demo_data():
    # Get instructor user
    try:
        instructor = User.objects.get(email='instructor@example.com')
    except User.DoesNotExist:
        print("Instructor user not found. Please load demo.json first.")
        return

    # Create categories
    category1, _ = Category.objects.get_or_create(
        name='Programming',
        defaults={'description': 'Programming and software development courses'}
    )
    category2, _ = Category.objects.get_or_create(
        name='Web Development', 
        defaults={'description': 'Web development and design courses'}
    )

    # Create courses
    course1, created = Course.objects.get_or_create(
        title='Python for Beginners',
        defaults={
            'description': 'Learn Python programming from scratch. Perfect for beginners who want to start their coding journey.',
            'instructor': instructor,
            'category': category1,
            'price': Decimal('1500.00'),
            'is_published': True
        }
    )
    
    course2, created = Course.objects.get_or_create(
        title='Django Web Development',
        defaults={
            'description': 'Build modern web applications with Django framework. Learn models, views, templates and more.',
            'instructor': instructor,
            'category': category2,
            'price': Decimal('2500.00'),
            'is_published': True
        }
    )
    
    course3, created = Course.objects.get_or_create(
        title='JavaScript Fundamentals',
        defaults={
            'description': 'Master JavaScript fundamentals and build interactive web applications.',
            'instructor': instructor,
            'category': category2,
            'price': Decimal('2000.00'),
            'is_published': True
        }
    )

    # Create some videos for the courses
    videos_data = [
        {'course': course1, 'title': 'Introduction to Python', 'order': 1, 'duration': 15},
        {'course': course1, 'title': 'Variables and Data Types', 'order': 2, 'duration': 20},
        {'course': course1, 'title': 'Control Structures', 'order': 3, 'duration': 25},
        
        {'course': course2, 'title': 'Setting up Django', 'order': 1, 'duration': 12},
        {'course': course2, 'title': 'Models and Database', 'order': 2, 'duration': 30},
        {'course': course2, 'title': 'Views and Templates', 'order': 3, 'duration': 28},
        
        {'course': course3, 'title': 'JavaScript Basics', 'order': 1, 'duration': 18},
        {'course': course3, 'title': 'Functions and Objects', 'order': 2, 'duration': 22},
        {'course': course3, 'title': 'DOM Manipulation', 'order': 3, 'duration': 24},
    ]
    
    # Create a dummy video file path for demo
    from django.core.files.base import ContentFile
    
    for video_data in videos_data:
        video, created = Video.objects.get_or_create(
            course=video_data['course'],
            title=video_data['title'],
            defaults={
                'order_number': video_data['order'],
                'duration': video_data['duration'],
                'video_file': 'videos/demo_placeholder.mp4',  # Placeholder path
                'description': f"Demo video: {video_data['title']}"
            }
        )
        if created:
            print(f"Created video: {video.title}")
    
    print(f"Demo data created successfully!")
    print(f"Created {Course.objects.count()} courses and {Video.objects.count()} videos")

if __name__ == '__main__':
    create_demo_data()
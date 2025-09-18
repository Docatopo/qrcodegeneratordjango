from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Course, Video, Category

User = get_user_model()

class AccessTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(email='s@example.com', username='s', password='pass')
        self.instructor = User.objects.create_user(email='i@example.com', username='i', password='pass')
        self.cat = Category.objects.create(name='Cat')
        self.course = Course.objects.create(title='C1', description='D', instructor=self.instructor, price=10, is_published=True, category=self.cat)
        self.video = Video.objects.create(course=self.course, title='V1', order_number=1, is_free_preview=True, video_file='videos/originals/test.mp4')

    def test_free_preview_access(self):
        self.client.login(username='s', password='pass')
        resp = self.client.get(reverse('courses:watch_video', args=[self.video.id]))
        self.assertEqual(resp.status_code, 200)

    def test_course_list(self):
        resp = self.client.get(reverse('courses:course_list'))
        self.assertEqual(resp.status_code, 200)

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

class User(AbstractUser):
    INSTRUCTOR = 'instructor'
    STUDENT = 'student'
    USER_TYPES = [(INSTRUCTOR, 'Instructor'), (STUDENT, 'Student')]

    SUB_FREE = 'free'
    SUB_PREMIUM = 'premium'
    SUB_PRO = 'pro'
    SUB_CHOICES = [(SUB_FREE, 'Free'), (SUB_PREMIUM, 'Premium'), (SUB_PRO, 'Pro')]

    user_type = models.CharField(max_length=20, choices=USER_TYPES, default=STUDENT)
    subscription_status = models.CharField(max_length=20, choices=SUB_CHOICES, default=SUB_FREE)
    subscription_end_date = models.DateTimeField(null=True, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)

    def has_active_subscription(self):
        if self.subscription_status in [self.SUB_PREMIUM, self.SUB_PRO] and self.subscription_end_date:
            return self.subscription_end_date > timezone.now()
        return False

from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from .models import Subscription

@shared_task
def send_enrollment_email(email, course_title):
    subject = 'Enrollment confirmed'
    body = f'''Dear Student,

You have successfully enrolled in {course_title}.

You can now access all course videos from your dashboard.

Thank you for choosing EduPlatform!

Best regards,
EduPlatform Team'''
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [email])

@shared_task
def send_subscription_email(email, plan):
    subject = 'Subscription activated'
    body = f'''Dear Student,

Your {plan} subscription has been successfully activated.

You now have access to:
- All course videos
{'- Download videos in high quality' if plan == 'pro' else ''}

Your subscription is valid for 30 days from today.

Thank you for choosing EduPlatform!

Best regards,
EduPlatform Team'''
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [email])

@shared_task
def send_subscription_renewal_reminders():
    """Send reminders for expiring subscriptions (M-Pesa doesn't auto-renew)"""
    # 3 days before expiry
    soon = timezone.now() + timedelta(days=3)
    expiring_soon = Subscription.objects.filter(
        current_period_end__date=soon.date(),
        status='active'
    )
    
    for sub in expiring_soon:
        subject = 'Subscription expiring soon'
        body = f'''Dear {sub.user.get_full_name() or sub.user.email},

Your {sub.plan} subscription will expire in 3 days on {sub.current_period_end.strftime("%B %d, %Y")}.

To continue enjoying uninterrupted access to all courses, please renew your subscription:
1. Visit the pricing page
2. Select your plan
3. Pay via M-Pesa

Renewal is quick and easy with M-Pesa!

Best regards,
EduPlatform Team'''
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [sub.user.email])
    
    # On expiry day
    today = timezone.now()
    expiring_today = Subscription.objects.filter(
        current_period_end__date=today.date(),
        status='active'
    )
    
    for sub in expiring_today:
        # Mark as expired
        sub.status = 'expired'
        sub.save()
        
        # Update user status
        sub.user.subscription_status = 'free'
        sub.user.subscription_end_date = None
        sub.user.save(update_fields=['subscription_status', 'subscription_end_date'])
        
        # Send expiry notification
        subject = 'Subscription expired'
        body = f'''Dear {sub.user.get_full_name() or sub.user.email},

Your {sub.plan} subscription has expired today.

You can still access free preview videos, but premium content is now locked.

Renew your subscription anytime to regain full access:
1. Visit the pricing page
2. Select your plan
3. Pay via M-Pesa

We hope to see you back soon!

Best regards,
EduPlatform Team'''
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [sub.user.email])

@shared_task
def send_payment_confirmation_sms(phone_number, amount, reference):
    """Send SMS confirmation via an SMS gateway (optional)"""
    # This would integrate with an SMS service like Africa's Talking
    # For now, we'll just log it
    print(f"SMS to {phone_number}: Payment of KES {amount} received. Ref: {reference}")

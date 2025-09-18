# EduPlatform

A Django 5-based educational video platform with subscriptions and one-time purchases via M-Pesa. Features secure streaming with signed URLs, dashboards for students and instructors, reviews, comments, progress tracking, and basic analytics.

## Requirements
- Python 3.10+
- Docker (optional, recommended)
- M-Pesa API credentials (Daraja API)

## Setup (Docker)
1. Copy env file:
   cp .env.example .env
2. Set M-Pesa credentials, email backend, and database in .env.
3. Build and run:
   docker compose up --build
4. Create superuser:
   docker compose exec web python manage.py createsuperuser

## Setup (Local)
1. python -m venv .venv && source .venv/bin/activate
2. pip install -r requirements.txt
3. cp .env.example .env and edit values
4. python manage.py migrate
5. python manage.py runserver

## Apps
- accounts: custom user and profiles
- courses: courses, videos, progress, reviews, comments
- payments: M-Pesa integration (STK Push), subscriptions, purchases
- dashboard: student and instructor dashboards, certificates

## M-Pesa Configuration
1. Get credentials from Safaricom Daraja portal (https://developer.safaricom.co.ke)
2. Set in .env:
   - MPESA_CONSUMER_KEY: Your consumer key
   - MPESA_CONSUMER_SECRET: Your consumer secret
   - MPESA_SHORTCODE: Business shortcode (174379 for sandbox)
   - MPESA_PASSKEY: Lipa na M-Pesa passkey
   - MPESA_ENVIRONMENT: 'sandbox' or 'production'
   - MPESA_CALLBACK_URL: Your callback URL for payment confirmations

## Payment Flow
1. User selects plan or course
2. Enters M-Pesa registered phone number
3. Receives STK push on phone
4. Enters M-Pesa PIN to confirm
5. System receives callback and activates subscription/enrollment

## Pricing
- Premium: KES 1,900/month (all videos)
- Pro: KES 3,900/month (all videos + downloads)
- Courses: Individual pricing in KES

## Media and Streaming
- Videos are streamed via /stream/<video_id> with signed tokens.
- Celery task transcodes videos to 480p/720p/1080p using ffmpeg.
- Pro subscribers can download videos.

## Tailwind
- Templates load Tailwind via CDN for development.

## Testing
- python manage.py test

## Admin Features
- Bulk upload videos on Course admin page
- Drag & drop video upload
- Inline video ordering
- M-Pesa transaction monitoring
- Payment history tracking

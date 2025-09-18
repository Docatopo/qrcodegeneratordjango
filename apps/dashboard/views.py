from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.db.models import Count, Sum
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
from apps.courses.models import Enrollment, Course, VideoProgress, Video
from apps.payments.models import Payment, CoursePurchase
from apps.accounts.forms import ProfileForm

@login_required
def student_dashboard(request):
    enrollments = Enrollment.objects.filter(user=request.user).select_related('course')
    continue_map = VideoProgress.objects.filter(user=request.user, completed=False).select_related('video')[:10]
    payments = Payment.objects.filter(user=request.user).order_by('-created_at')[:10]
    return render(request, 'dashboard/student.html', {'enrollments': enrollments, 'continue_map': continue_map, 'payments': payments})

@login_required
def instructor_dashboard(request):
    courses = Course.objects.filter(instructor=request.user).annotate(enroll_count=Count('enrollments'))
    revenue = CoursePurchase.objects.filter(course__instructor=request.user).aggregate(total=Sum('amount'))['total'] or 0
    views = VideoProgress.objects.filter(video__course__instructor=request.user).count()
    return render(request, 'dashboard/instructor.html', {'courses': courses, 'revenue': revenue, 'views': views})

@login_required
def certificate(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    prog = VideoProgress.objects.filter(user=request.user, video__course=course).count()
    total = course.videos.count()
    if total and prog >= total:
        img = Image.new('RGB', (1600, 1200), color=(245, 245, 245))
        draw = ImageDraw.Draw(img)
        title_font = ImageFont.load_default()
        body_font = ImageFont.load_default()
        draw.text((200, 200), 'Certificate of Completion', fill=(0,0,0), font=title_font)
        draw.text((200, 400), f"This certifies that {request.user.get_full_name() or request.user.email}", fill=(0,0,0), font=body_font)
        draw.text((200, 500), f"has completed {course.title}", fill=(0,0,0), font=body_font)
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        response = HttpResponse(buffer.getvalue(), content_type='image/png')
        response['Content-Disposition'] = f'attachment; filename="certificate_{course.id}.png"'
        return response
    return render(request, 'dashboard/certificate_locked.html', {'course': course})

@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('dashboard:profile')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'dashboard/profile.html', {'form': form})

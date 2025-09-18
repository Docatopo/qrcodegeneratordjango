from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, FileResponse, HttpResponseForbidden, HttpResponse
from django.utils import timezone
from django.core.signing import TimestampSigner, BadSignature, SignatureExpired
from django.conf import settings
from django.db.models import Q, Count
from django.core.cache import cache
from pathlib import Path
import boto3
from .models import Course, Video, VideoProgress, Enrollment, Review, VideoComment
from .forms import ReviewForm, CommentForm

signer = TimestampSigner()

def landing(request):
    courses = Course.objects.filter(is_published=True).annotate(review_count=Count('reviews'))[:8]
    return render(request, 'landing/index.html', {'courses': courses})

def about(request):
    return render(request, 'about.html')

def contact(request):
    return render(request, 'contact.html')

def course_list(request):
    courses = Course.objects.filter(is_published=True)
    return render(request, 'courses/list.html', {'courses': courses})

def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk, is_published=True)
    reviews = course.reviews.select_related('user').all()
    form = ReviewForm()
    return render(request, 'courses/detail.html', {'course': course, 'reviews': reviews, 'form': form})

@login_required
def watch_video(request, video_id):
    video = get_object_or_404(Video, pk=video_id, course__is_published=True)
    user = request.user
    can_access = False
    if video.is_free_preview:
        can_access = True
    elif user.has_active_subscription():
        can_access = True
    else:
        can_access = Enrollment.objects.filter(user=user, course=video.course).exists()
    if not can_access:
        return redirect('payments:pricing')
    token = signer.sign(f"{user.id}:{video.id}")
    next_video = video.course.videos.filter(order_number__gt=video.order_number).order_by('order_number').first()
    prev_video = video.course.videos.filter(order_number__lt=video.order_number).order_by('-order_number').first()
    return render(request, 'courses/watch.html', {'video': video, 'token': token, 'next_video': next_video, 'prev_video': prev_video})

@login_required
def stream_video(request, video_id):
    token = request.GET.get('token')
    try:
        raw = signer.unsign(token, max_age=300)
        user_id, vid_id = map(int, raw.split(':'))
        if user_id != request.user.id or vid_id != video_id:
            return HttpResponseForbidden()
    except (BadSignature, SignatureExpired, ValueError):
        return HttpResponseForbidden()
    video = get_object_or_404(Video, pk=video_id)
    quality = request.GET.get('q')
    file_field = video.video_file
    if quality == '1080p' and video.video_1080p:
        file_field = video.video_1080p
    elif quality == '720p' and video.video_720p:
        file_field = video.video_720p
    elif quality == '480p' and video.video_480p:
        file_field = video.video_480p
    path = getattr(file_field, 'path', None)
    download = request.GET.get('download') == '1'
    if not path:
        if getattr(settings, 'AWS_STORAGE_BUCKET_NAME', '') and getattr(file_field, 'name', ''):
            s3 = boto3.client('s3', region_name=getattr(settings, 'AWS_S3_REGION_NAME', None))
            disp = 'attachment' if download else 'inline'
            url = s3.generate_presigned_url('get_object', Params={
                'Bucket': settings.AWS_STORAGE_BUCKET_NAME,
                'Key': file_field.name,
                'ResponseContentDisposition': disp
            }, ExpiresIn=300)
            return redirect(url)
        return HttpResponse(status=404)
    response = FileResponse(open(path, 'rb'))
    disp = 'attachment' if download else 'inline'
    response['Content-Disposition'] = f'{disp}; filename="{Path(path).name}"'
    response['X-Content-Type-Options'] = 'nosniff'
    return response

@login_required
def update_progress(request, video_id):
    key = f"progress:{request.user.id}:{video_id}"
    last = cache.get(key)
    now = timezone.now().timestamp()
    if last and now - last < 2:
        return JsonResponse({'ok': False, 'rate_limited': True})
    cache.set(key, now, 10)
    video = get_object_or_404(Video, pk=video_id)
    dur = int(request.POST.get('watched', 0))
    completed = request.POST.get('completed') == 'true'
    vp, _ = VideoProgress.objects.get_or_create(user=request.user, video=video)
    if dur > vp.watched_duration:
        vp.watched_duration = dur
    vp.completed = completed or vp.completed
    vp.save()
    return JsonResponse({'ok': True})

def search(request):
    q = request.GET.get('q', '')
    courses = Course.objects.filter(is_published=True).filter(Q(title__icontains=q) | Q(description__icontains=q))
    return render(request, 'courses/search.html', {'courses': courses, 'q': q})

@login_required
def submit_review(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            r = form.save(commit=False)
            r.course = course
            r.user = request.user
            r.save()
    return redirect('courses:course_detail', pk=course_id)

@login_required
def submit_comment(request, video_id):
    video = get_object_or_404(Video, pk=video_id)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.video = video
            c.user = request.user
            c.save()
    return redirect('courses:watch_video', video_id=video_id)

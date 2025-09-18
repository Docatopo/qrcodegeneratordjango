from django.contrib import admin
from django.utils.safestring import mark_safe
from django.urls import path
from django import forms
from django.shortcuts import redirect
from django.db import models
from .models import Course, Video, Category, VideoProgress, Enrollment, Review, VideoComment

class VideoInline(admin.TabularInline):
    model = Video
    fields = ('order_number', 'title', 'is_free_preview', 'video_file', 'thumbnail')
    extra = 0

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'instructor', 'price', 'is_published', 'created_at')
    list_filter = ('is_published', 'created_at', 'category')
    search_fields = ('title', 'description', 'instructor__username')
    inlines = [VideoInline]
    actions = ['make_published', 'make_unpublished']

    change_form_template = 'admin/courses/course_change_form.html'

    def make_published(self, request, queryset):
        queryset.update(is_published=True)
    make_published.short_description = 'Mark selected courses as published'

    def make_unpublished(self, request, queryset):
        queryset.update(is_published=False)
    make_unpublished.short_description = 'Mark selected courses as unpublished'

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path('<path:object_id>/bulk-upload/', self.admin_site.admin_view(self.bulk_upload), name='courses_course_bulk_upload'),
        ]
        return custom + urls

    def bulk_upload(self, request, object_id):
        from django.contrib import messages
        from django.shortcuts import get_object_or_404
        course = get_object_or_404(Course, pk=object_id)
        if request.method == 'POST':
            files = request.FILES.getlist('files')
            start_order = course.videos.aggregate(m=models.Max('order_number'))['m'] or 0
            for idx, f in enumerate(files, start=1):
                Video.objects.create(course=course, title=f.name, video_file=f, order_number=start_order+idx)
            messages.success(request, f'Uploaded {len(files)} videos')
            return redirect(f'../../{object_id}/change/')
        return redirect(f'../../{object_id}/change/')

@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order_number', 'is_free_preview', 'upload_date', 'preview')
    list_editable = ('order_number', 'is_free_preview')
    list_filter = ('course', 'is_free_preview')
    search_fields = ('title', 'course__title')
    fields = ('course', 'title', 'description', 'video_file', 'video_480p', 'video_720p', 'video_1080p', 'duration', 'order_number', 'is_free_preview', 'thumbnail', 'questions_file', 'answers_file', 'upload_date')

    def preview(self, obj):
        if obj.thumbnail:
            return mark_safe(f'<img src="{obj.thumbnail.url}" style="height:40px;"/>')
        return ''

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ('name',)

@admin.register(VideoProgress)
class VideoProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'video', 'watched_duration', 'completed', 'last_watched')
    list_filter = ('completed', 'last_watched')

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'created_at')
    search_fields = ('user__email', 'course__title')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('course', 'user', 'rating', 'created_at')
    list_filter = ('rating',)

@admin.register(VideoComment)
class VideoCommentAdmin(admin.ModelAdmin):
    list_display = ('video', 'user', 'created_at')

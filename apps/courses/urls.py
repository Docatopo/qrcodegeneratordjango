from django.urls import path
from . import views

app_name = 'courses'
urlpatterns = [
    path('', views.landing, name='landing'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('courses/', views.course_list, name='course_list'),
    path('course/<int:pk>/', views.course_detail, name='course_detail'),
    path('watch/<int:video_id>/', views.watch_video, name='watch_video'),
    path('stream/<int:video_id>/', views.stream_video, name='stream_video'),
    path('progress/<int:video_id>/', views.update_progress, name='update_progress'),
    path('search/', views.search, name='search'),
    path('review/<int:course_id>/', views.submit_review, name='submit_review'),
    path('comment/<int:video_id>/', views.submit_comment, name='submit_comment'),
]
from django.urls import path
from . import views

app_name = 'dashboard'
urlpatterns = [
    path('', views.student_dashboard, name='student_dashboard'),
    path('instructor/', views.instructor_dashboard, name='instructor_dashboard'),
    path('certificate/<int:course_id>/', views.certificate, name='certificate'),
    path('profile/', views.profile, name='profile'),
]
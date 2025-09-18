from django.urls import path
from . import views

app_name = 'payments'
urlpatterns = [
    path('pricing/', views.pricing, name='pricing'),
    path('subscribe/<str:plan>/', views.subscribe, name='subscribe'),
    path('buy/course/<int:course_id>/', views.buy_course, name='buy_course'),
    path('check-status/<int:transaction_id>/', views.check_status, name='check_status'),
    path('mpesa/callback/', views.mpesa_callback, name='mpesa_callback'),
    path('history/', views.payment_history, name='payment_history'),
    path('success/', views.success, name='success'),
    path('cancel/', views.cancel, name='cancel'),
]
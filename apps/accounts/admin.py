from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from .models import User

@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = DjangoUserAdmin.fieldsets + (
        ('Subscription', {
            'fields': ('user_type', 'subscription_status', 'subscription_end_date', 'phone_number', 'profile_picture')
        }),
    )
    list_display = ('username', 'email', 'user_type', 'subscription_status', 'subscription_end_date', 'is_staff')
    list_filter = ('user_type', 'subscription_status', 'is_staff', 'is_superuser', 'is_active')

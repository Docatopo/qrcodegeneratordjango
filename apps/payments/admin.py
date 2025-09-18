from django.contrib import admin
from .models import Subscription, CoursePurchase, Payment, MpesaTransaction

@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan', 'status', 'current_period_end', 'phone_number')
    search_fields = ('user__email', 'phone_number')
    list_filter = ('plan', 'status')

@admin.register(CoursePurchase)
class CoursePurchaseAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'amount', 'currency', 'mpesa_receipt', 'created_at')
    search_fields = ('user__email', 'course__title', 'mpesa_receipt')

@admin.register(MpesaTransaction)
class MpesaTransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'phone_number', 'status', 'mpesa_receipt', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('user__email', 'phone_number', 'mpesa_receipt', 'merchant_request_id', 'checkout_request_id')
    readonly_fields = ('merchant_request_id', 'checkout_request_id', 'result_code', 'result_desc')

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('user', 'type', 'amount', 'currency', 'mpesa_receipt', 'created_at')
    search_fields = ('user__email', 'mpesa_receipt')
    list_filter = ('type', 'created_at')

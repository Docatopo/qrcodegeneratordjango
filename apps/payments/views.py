from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse, HttpResponseBadRequest, JsonResponse
from django.conf import settings
from django.utils import timezone
from django.contrib import messages
import json
from datetime import timedelta
from apps.courses.models import Course, Enrollment
from .models import Subscription, CoursePurchase, Payment, MpesaTransaction
from .mpesa import MpesaClient

@login_required
def pricing(request):
    return render(request, 'payments/pricing.html', {
        'premium_price': settings.PREMIUM_PRICE_KES,
        'pro_price': settings.PRO_PRICE_KES,
        'currency': settings.CURRENCY
    })

@login_required
def subscribe(request, plan):
    if request.method == 'POST':
        phone = request.POST.get('phone_number')
        
        mpesa = MpesaClient()
        phone = mpesa.validate_phone_number(phone)
        
        if not phone:
            messages.error(request, 'Invalid phone number format')
            return redirect('payments:pricing')
        
        # Determine amount based on plan
        if plan == 'premium':
            amount = settings.PREMIUM_PRICE_KES
            desc = 'Premium Subscription - 30 days'
        elif plan == 'pro':
            amount = settings.PRO_PRICE_KES
            desc = 'Pro Subscription - 30 days'
        else:
            return HttpResponseBadRequest('Invalid plan')
        
        # Generate unique reference
        reference = f"SUB-{plan.upper()}-{request.user.id}-{timezone.now().strftime('%Y%m%d%H%M%S')}"
        
        # Initiate STK push
        callback_url = request.build_absolute_uri('/payments/mpesa/callback/')
        response = mpesa.stk_push(
            phone_number=phone,
            amount=amount,
            account_reference=reference,
            transaction_desc=desc,
            callback_url=callback_url
        )
        
        if response and response.get('ResponseCode') == '0':
            # Save transaction record
            transaction = MpesaTransaction.objects.create(
                user=request.user,
                merchant_request_id=response['MerchantRequestID'],
                checkout_request_id=response['CheckoutRequestID'],
                amount=amount,
                phone_number=phone,
                reference=reference,
                description=desc,
                subscription_plan=plan
            )
            
            # Update user's subscription phone number
            sub, _ = Subscription.objects.get_or_create(user=request.user)
            sub.phone_number = phone
            sub.save()
            
            messages.info(request, 'Please check your phone and enter M-Pesa PIN to complete payment')
            return redirect('payments:check_status', transaction_id=transaction.id)
        else:
            messages.error(request, 'Failed to initiate payment. Please try again.')
            return redirect('payments:pricing')
    
    return render(request, 'payments/subscribe.html', {'plan': plan})

@login_required
def buy_course(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    
    if request.method == 'POST':
        phone = request.POST.get('phone_number')
        
        mpesa = MpesaClient()
        phone = mpesa.validate_phone_number(phone)
        
        if not phone:
            messages.error(request, 'Invalid phone number format')
            return redirect('courses:course_detail', pk=course_id)
        
        # Generate unique reference
        reference = f"COURSE-{course.id}-{request.user.id}-{timezone.now().strftime('%Y%m%d%H%M%S')}"
        desc = f"Purchase: {course.title[:50]}"
        
        # Initiate STK push
        callback_url = request.build_absolute_uri('/payments/mpesa/callback/')
        response = mpesa.stk_push(
            phone_number=phone,
            amount=float(course.price),
            account_reference=reference,
            transaction_desc=desc,
            callback_url=callback_url
        )
        
        if response and response.get('ResponseCode') == '0':
            # Save transaction record
            transaction = MpesaTransaction.objects.create(
                user=request.user,
                merchant_request_id=response['MerchantRequestID'],
                checkout_request_id=response['CheckoutRequestID'],
                amount=course.price,
                phone_number=phone,
                reference=reference,
                description=desc,
                course=course
            )
            
            messages.info(request, 'Please check your phone and enter M-Pesa PIN to complete payment')
            return redirect('payments:check_status', transaction_id=transaction.id)
        else:
            messages.error(request, 'Failed to initiate payment. Please try again.')
            return redirect('courses:course_detail', pk=course_id)
    
    return render(request, 'payments/buy_course.html', {'course': course})

@login_required
def check_status(request, transaction_id):
    transaction = get_object_or_404(MpesaTransaction, pk=transaction_id, user=request.user)
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        # AJAX request for status check
        return JsonResponse({
            'status': transaction.status,
            'result_desc': transaction.result_desc
        })
    
    return render(request, 'payments/check_status.html', {'transaction': transaction})

@csrf_exempt
def mpesa_callback(request):
    """Handle M-Pesa callback"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            stk_callback = data.get('Body', {}).get('stkCallback', {})
            
            merchant_request_id = stk_callback.get('MerchantRequestID')
            checkout_request_id = stk_callback.get('CheckoutRequestID')
            result_code = stk_callback.get('ResultCode')
            result_desc = stk_callback.get('ResultDesc')
            
            # Find the transaction
            transaction = MpesaTransaction.objects.filter(
                merchant_request_id=merchant_request_id,
                checkout_request_id=checkout_request_id
            ).first()
            
            if transaction:
                transaction.result_code = str(result_code)
                transaction.result_desc = result_desc
                
                if result_code == 0:
                    # Payment successful
                    transaction.status = MpesaTransaction.SUCCESS
                    
                    # Extract callback metadata
                    callback_metadata = stk_callback.get('CallbackMetadata', {})
                    items = callback_metadata.get('Item', [])
                    
                    for item in items:
                        if item['Name'] == 'MpesaReceiptNumber':
                            transaction.mpesa_receipt = item['Value']
                        elif item['Name'] == 'TransactionDate':
                            # Parse transaction date (format: YYYYMMDDHHMMSS)
                            date_str = str(item['Value'])
                            transaction.transaction_date = timezone.now()
                    
                    transaction.save()
                    
                    # Process the successful payment
                    process_successful_payment(transaction)
                else:
                    # Payment failed
                    transaction.status = MpesaTransaction.FAILED
                    transaction.save()
            
            return JsonResponse({'ResultCode': 0, 'ResultDesc': 'Success'})
        except Exception as e:
            print(f"Error processing callback: {e}")
            return JsonResponse({'ResultCode': 1, 'ResultDesc': 'Failed'})
    
    return HttpResponseBadRequest()

def process_successful_payment(transaction):
    """Process successful M-Pesa payment"""
    user = transaction.user
    
    if transaction.subscription_plan:
        # Process subscription
        sub, _ = Subscription.objects.get_or_create(user=user)
        sub.plan = transaction.subscription_plan
        sub.status = 'active'
        sub.current_period_end = timezone.now() + timedelta(days=30)
        sub.last_payment_date = timezone.now()
        sub.save()
        
        # Update user subscription status
        user.subscription_status = transaction.subscription_plan
        user.subscription_end_date = sub.current_period_end
        user.save(update_fields=['subscription_status', 'subscription_end_date'])
        
        # Create payment record
        Payment.objects.create(
            user=user,
            type='subscription',
            amount=transaction.amount,
            currency=settings.CURRENCY,
            mpesa_receipt=transaction.mpesa_receipt,
            mpesa_transaction=transaction
        )
        
        # Send email notification
        try:
            from .tasks import send_subscription_email
            send_subscription_email.delay(user.email, sub.plan)
        except Exception:
            pass
    
    elif transaction.course:
        # Process course purchase
        course = transaction.course
        
        # Create course purchase record
        CoursePurchase.objects.get_or_create(
            user=user,
            course=course,
            defaults={
                'amount': transaction.amount,
                'currency': settings.CURRENCY,
                'mpesa_receipt': transaction.mpesa_receipt
            }
        )
        
        # Create enrollment
        Enrollment.objects.get_or_create(user=user, course=course)
        
        # Create payment record
        Payment.objects.create(
            user=user,
            type='one_time',
            amount=transaction.amount,
            currency=settings.CURRENCY,
            mpesa_receipt=transaction.mpesa_receipt,
            mpesa_transaction=transaction
        )
        
        # Send email notification
        try:
            from .tasks import send_enrollment_email
            send_enrollment_email.delay(user.email, course.title)
        except Exception:
            pass

@login_required
def payment_history(request):
    payments = Payment.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'payments/history.html', {'payments': payments})

@login_required
def success(request):
    return render(request, 'payments/success.html')

@login_required
def cancel(request):
    return render(request, 'payments/cancel.html')
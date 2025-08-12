from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.core.mail import EmailMessage
from django.utils import timezone
from django.urls import reverse
from cart.models import Payment
from .models import PasswordReset, Profile


def RegisterView(request):

    if request.method == "POST":
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        user_data_has_error = False

        if User.objects.filter(username=username).exists():
            user_data_has_error = True
            messages.error(request, "Username already exists")

        if User.objects.filter(email=email).exists():
            user_data_has_error = True
            messages.error(request, "Email already exists")

        if len(password) < 5:
            user_data_has_error = True
            messages.error(request, "Password must be at least 5 characters")

        if user_data_has_error:
            return redirect('Core:register')
        else:
            new_user = User.objects.create_user(
                first_name=first_name,
                last_name=last_name,
                email=email, 
                username=username,
                password=password
            )
            messages.success(request, "Account created. Login now")
            return redirect('Core:login')

    return render(request, 'register.html')

def LoginView(request):

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            return redirect('food_app:home')
        
        else:
            messages.error(request, "Invalid login credentials")
            return redirect('Core:login')

    return render(request, 'login.html')

def LogoutView(request):

    logout(request)

    return redirect('Core:login')

def ForgotPassword(request):

    if request.method == "POST":
        email = request.POST.get('email')

        try:
            user = User.objects.get(email=email)

            new_password_reset = PasswordReset(user=user)
            new_password_reset.save()

            password_reset_url = reverse('Core:reset-password', kwargs={'reset_id': new_password_reset.reset_id})

            full_password_reset_url = f'{request.scheme}://{request.get_host()}{password_reset_url}'

            email_body = f'Reset your password using the link below:\n\n\n{full_password_reset_url}'
        
            email_message = EmailMessage(
                'Reset your password', # email subject
                email_body,
                settings.EMAIL_HOST_USER, # email sender
                [email] # email  receiver 
            )

            email_message.fail_silently = True
            email_message.send()

            return redirect('Core:password-reset-sent', reset_id=new_password_reset.reset_id)

        except User.DoesNotExist:
            messages.error(request, f"No user with email '{email}' found")
            return redirect('Core:forgot-password')

    return render(request, 'forgot_password.html')

def PasswordResetSent(request, reset_id):

    if PasswordReset.objects.filter(reset_id=reset_id).exists():
        return render(request, 'Core:password_reset_sent.html')
    else:
        # redirect to forgot password page if code does not exist
        messages.error(request, 'Invalid reset id')
        return redirect('Core:forgot-password')

def ResetPassword(request, reset_id):
    try:
        password_reset_id = PasswordReset.objects.get(reset_id=reset_id)

        if request.method == "POST":
            password = request.POST.get('password')
            confirm_password = request.POST.get('confirm_password')

            passwords_have_error = False

            if password != confirm_password:
                passwords_have_error = True
                messages.error(request, 'Passwords do not match')

            if len(password) < 5:
                passwords_have_error = True
                messages.error(request, 'Password must be at least 5 characters long')

            expiration_time = password_reset_id.created_when + timezone.timedelta(minutes=10)

            if timezone.now() > expiration_time:
                passwords_have_error = True
                messages.error(request, 'Reset link has expired')

                password_reset_id.delete()

            if not passwords_have_error:
                user = password_reset_id.user
                user.set_password(password)
                user.save()

                password_reset_id.delete()

                messages.success(request, 'Password reset. Proceed to login')
                return redirect('Core:login')
            else:
                # redirect back to password reset page and display errors
                return redirect('Core:reset-password', reset_id=reset_id)

    
    except PasswordReset.DoesNotExist:
        
        # redirect to forgot password page if code does not exist
        messages.error(request, 'Invalid reset id')
        return redirect('Core:forgot-password')

    return render(request, 'Core:reset_password.html')

@login_required
def profile_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    payments = Payment.objects.filter(user=request.user).order_by('-created_at')

    return render(request, 'Core/profile.html', {
        'profile': profile,
        'payments': payments
    })

@login_required
def payment_detail_view(request, payment_id):
    payment = get_object_or_404(Payment, id=payment_id)

    # Debugging
    if payment.cart:
        products = payment.cart.cart_items.all()  # Fetch all cart items
    elif payment.product:
        products = [{'product': payment.product, 'price': payment.product.price}]
    else:
        products = []  # No products associated

    return render(request, 'Core/order_detail.html', {
        'payment': payment,
        'products': products,  # Explicitly pass products for debugging
    })


@login_required
def update_profile_view(request):
    profile = Profile.objects.get(user=request.user)

    if request.method == "POST":
        # Check if it's a profile picture update
        if 'profile_picture' in request.FILES:
            profile.profile_picture = request.FILES['profile_picture']
            profile.save()
            messages.success(request, 'Profile picture updated successfully!')
            return redirect('Core:update_profile')
        
        # Otherwise, handle personal details update
        profile.phone_number = request.POST.get('phone_number')
        profile.address = request.POST.get('address')
        profile.date_of_birth = request.POST.get('date_of_birth')
        profile.save()
        messages.success(request, 'Profile details updated successfully!')
        return redirect('Core:profile')

    return render(request, 'Core/update_profile.html', {'profile': profile})

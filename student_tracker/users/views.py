from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.db.models import Q
import random

from users.models import CustomUser, StudentProfile, FacultyProfile

def index_view(request):
    return render(request, 'users/index.html')

def login_view(request):
    if request.user.is_authenticated:
        if request.user.role == 'faculty':
            return redirect('faculty_dashboard')
        elif request.user.role == 'student':
            return redirect('student_dashboard')
        elif request.user.role == 'admin':
            return redirect('admin_dashboard')
        return redirect('index')

    if request.method == 'POST':
        identifier = request.POST.get('identifier', '').strip()
        password = request.POST.get('password')
        selected_role = request.POST.get('role')

        # Use the custom backend which supports both email and username
        user = authenticate(request, username=identifier, password=password)
        
        if user is not None:
            if user.role != selected_role:
                messages.error(request, f'Invalid role selected for this account.')
            else:
                login(request, user)
                if user.role == 'faculty':
                    return redirect('faculty_dashboard')
                elif user.role == 'student':
                    return redirect('student_dashboard')
                elif user.role == 'admin':
                    return redirect('admin_dashboard')
                return redirect('index')
        else:
            messages.error(request, 'Invalid credentials.')
            
    return render(request, 'users/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        reg_no = request.POST.get('reg_no')
        role = request.POST.get('role')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'users/signup.html')

        # Check if user exists
        if CustomUser.objects.filter(username=reg_no).exists() or CustomUser.objects.filter(email=email).exists():
            messages.error(request, 'User with this Register No or Email already exists.')
            return render(request, 'users/signup.html')

        try:
            # Create Custom User
            user = CustomUser.objects.create_user(username=reg_no, email=email, password=password)
            user.first_name = full_name
            user.role = role
            user.save()

            # Create Profile based on role
            if role == 'student':
                StudentProfile.objects.create(user=user, enrollment_number=reg_no, semester=1)
            elif role == 'faculty':
                FacultyProfile.objects.create(user=user, employee_id=reg_no)

            messages.success(request, 'Account created successfully! Please login.')
            return redirect('login')
        except Exception as e:
            messages.error(request, f'Error creating account: {str(e)}')
            
    return render(request, 'users/signup.html')

def forgot_password_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        
        try:
            user = CustomUser.objects.get(email=email)
            # Generate 6 digit OTP
            otp = str(random.randint(100000, 999999))
            
            # Save OTP to session for checking later
            request.session['reset_otp'] = otp
            request.session['reset_email'] = email
            
            # Dispatch Mail
            try:
                send_mail(
                    'Password Reset Request - Student Tracker',
                    f'Your Password Reset OTP is: {otp}\nDo not share this with anyone.',
                    settings.EMAIL_HOST_USER,
                    [email],
                    fail_silently=False,
                )
                messages.success(request, 'OTP has been sent to your email address.')
                return redirect('verify_otp')
            except Exception as e:
                # Fallback print for development visibility
                print(f"SMTP Error: {str(e)}")
                messages.error(request, 'Failed to send email. Please check server configuration.')
                return render(request, 'users/forgot_password.html')

        except CustomUser.DoesNotExist:
            messages.error(request, 'No account found with that email address.')
            
    return render(request, 'users/forgot_password.html')

def verify_otp_view(request):
    if 'reset_email' not in request.session:
        return redirect('forgot_password')
        
    if request.method == 'POST':
        submitted_otp = request.POST.get('otp')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_new_password')
        
        saved_otp = request.session.get('reset_otp')
        
        if submitted_otp != saved_otp:
            messages.error(request, 'Invalid OTP. Please try again.')
            return render(request, 'users/verify_otp.html')
            
        if new_password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'users/verify_otp.html')
            
        try:
            # Commit the new password
            user_email = request.session.get('reset_email')
            user = CustomUser.objects.get(email=user_email)
            user.set_password(new_password)
            user.save()
            
            # Clean session data
            del request.session['reset_otp']
            del request.session['reset_email']
            
            messages.success(request, 'Password reset successfully! You can now login.')
            return redirect('login')
        except CustomUser.DoesNotExist:
            messages.error(request, 'Fatal error updating user.')
            
    return render(request, 'users/verify_otp.html')

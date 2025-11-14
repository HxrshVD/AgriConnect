from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .models import CustomUser

def home(request):
    return render(request, 'core/home.html')

def about(request):
    return render(request, 'core/about.html')

def contact(request):
    return render(request, 'core/contact.html')

def farmer_profile(request):
    return render(request, 'core/farmer_profile.html')


def auth_page(request):
    return render(request, 'core/auth.html')

def signup_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        confirm = request.POST.get('confirm_password')

        if password != confirm:
            messages.error(request, "Passwords do not match!")
            return redirect('core:auth')

        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect('core:auth')

        # Create user
        user = CustomUser.objects.create_user(username=email, email=email, password=password)
        user.first_name = name
        user.phone = phone
        user.save()

        messages.success(request, "Account created successfully! Please log in.")
        return redirect('core:auth')

    return redirect('core:auth')


def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(request, username=email, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name}!")
            return redirect('accounts:profile')
        else:
            messages.error(request, "Invalid credentials.")
            return redirect('core:auth')

    return redirect('core:auth')

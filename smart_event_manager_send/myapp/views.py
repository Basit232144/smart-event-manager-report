from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import User
from events.models import Event, Enrollment

# ---------------- REGISTER (Updated to Pro Level) ----------------
def register_view(request):
    if request.method == "POST":
        full_name = request.POST.get('full_name') # Naya field
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password') # Naya field
        role = request.POST.get('role')

        # 1. Khali fields check karna
        if not email or not password or not full_name or not role:
            messages.error(request, "All fields are required.")
            return render(request, 'register.html')

        # 2. Password matching check
        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return render(request, 'register.html')

        # 3. Email uniqueness check
        if User.objects.filter(email=email).exists():
            messages.error(request, "This email is already registered.")
            return render(request, 'register.html')

        try:
            # create_user automatically password ko hash (secure) karta hai
            user = User.objects.create_user(email=email, password=password)
            user.first_name = full_name  # Full Name ko first_name mein save kar rahe hain
            user.role = role
            user.save()
            
            messages.success(request, f"Welcome {full_name}! Registration successful. Please login.")
            return redirect('login')
        except Exception as e:
            messages.error(request, f"An error occurred: {str(e)}")
            return render(request, 'register.html')

    return render(request, 'register.html')

# ---------------- LOGIN ----------------
def login_view(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, "Welcome back!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid email or password.")
            return redirect('login')

    return render(request, 'login.html')

# ---------------- LOGOUT ----------------
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')

# ---------------- DASHBOARD (Universal) ----------------
@login_required
def dashboard_view(request):
    user = request.user
    if user.role == 'organizer':
        events = Event.objects.filter(organizer=user)
        return render(request, 'events/organizer_dashboard.html', {'events': events})
    else:
        # All available events for participants to see
        all_events = Event.objects.all()
        enrollments = Enrollment.objects.filter(participant=user)
        return render(request, 'events/participent_dashboard.html', {
            'events': all_events,
            'enrollments': enrollments
        })

# ---------------- EVENT DETAIL ----------------
@login_required
def event_detail_view(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    enrolled = Enrollment.objects.filter(event=event, participant=request.user).exists()
    return render(request, 'events/event_detail.html', {
        'event': event, 
        'enrolled': enrolled
    })

# ---------------- ENROLL EVENT ----------------
@login_required
def enroll_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    user = request.user

    if user.role == 'organizer':
        messages.warning(request, "Organizers cannot enroll in events.")
        return redirect('dashboard')

    if event.enrolled_count >= event.capacity:
        messages.error(request, "Sorry, this event is already full.")
        return redirect('event_detail', event_id=event.id)

    if Enrollment.objects.filter(event=event, participant=user).exists():
        messages.info(request, "You are already enrolled.")
    else:
        Enrollment.objects.create(event=event, participant=user)
        messages.success(request, "Registration confirmed!")

    return redirect('event_detail', event_id=event.id)

# ---------------- PROFILE VIEW (Naya Pro Feature) ----------------
@login_required
def profile_view(request):
    user = request.user
    if request.method == "POST":
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        new_password = request.POST.get('new_password')

        if full_name:
            user.first_name = full_name
        if email:
            # Check karein ke email koi aur to use nahi kar raha
            if User.objects.filter(email=email).exclude(id=user.id).exists():
                messages.error(request, "This email is already taken.")
                return redirect('profile')
            user.email = email
        
        if new_password:
            user.set_password(new_password)
            user.save()
            # Password change karne ke baad session update karna lazmi hai
            update_session_auth_hash(request, user)
        else:
            user.save()

        messages.success(request, "Your profile has been updated!")
        return redirect('profile')

    return render(request, 'profile.html', {'user': user})

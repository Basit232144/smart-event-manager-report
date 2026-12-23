from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from .models import Event, Enrollment
from datetime import datetime
from django.utils import timezone
import qrcode
import io
import base64
import csv
from django.http import HttpResponse
from django.db.models import Q
from django.contrib.auth import get_user_model

# Helper Function: Date aur Time ko handle karne ke liye
def parse_datetime(dt_str):
    """HTML input se aane wale mukhtalif formats ko handle karta hai."""
    if not dt_str:
        return None
    
    clean_dt = dt_str.replace('T', ' ') # datetime-local handle karne ke liye
    
    formats = ['%Y-%m-%d %H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d', '%d/%m/%Y %H:%M']
    for fmt in formats:
        try:
            dt_obj = datetime.strptime(clean_dt, fmt)
            return timezone.make_aware(dt_obj)
        except ValueError:
            continue
    return None

# ---------------- DASHBOARD (SEARCH & FILTER) ----------------
@login_required
def dashboard(request):
    """Navbar ke search bar se 'q' aur category filter leta hai."""
    query = request.GET.get('q', '') 
    category_filter = request.GET.get('category', '') # Naya Category Filter
    
    events = Event.objects.all()

    # Search Logic
    if query:
        events = events.filter(
            Q(title__icontains=query) | 
            Q(description__icontains=query) |
            Q(venue__icontains=query) 
        )
    
    # Category Filter Logic
    if category_filter:
        events = events.filter(category=category_filter)

    events = events.distinct().order_by('-date')

    context = {
        'events': events,
        'search_query': query,
        'selected_category': category_filter,
        'now': timezone.now()
    }
    return render(request, 'events/dashboard.html', context)

# ---------------- EVENT DETAIL ----------------
@login_required
def event_detail(request, event_id):
    # Event Detail View: Event ki maloomat dikhane aur enrollment status check karne ke liye
    event = get_object_or_404(Event, id=event_id)
    is_organizer = (event.organizer == request.user)
    is_enrolled = Enrollment.objects.filter(event=event, participant=request.user).exists()
    
    context = {
        'event': event,
        'is_organizer': is_organizer,
        'enrolled': is_enrolled, # HTML mein humne 'enrolled' use kiya hai isliye yahan variable ka naam change kiya
    }
    return render(request, 'events/event_detail.html', context)

@login_required
def enroll_in_event(request, event_id):
    # Action Function: Participant ko event mein register karne aur seats manage karne ke liye
    event = get_object_or_404(Event, id=event_id)
    
    # Validation: Check karna ke user pehle se enroll to nahi
    if Enrollment.objects.filter(event=event, participant=request.user).exists():
        messages.warning(request, "You are already enrolled in this event.")
    
    # Validation: Check karna ke seats khali hain ya nahi
    elif event.remaining_seats <= 0:
        messages.error(request, "Sorry, this event is already full.")
        
    else:
        # Success Action: Naya enrollment record banana
        Enrollment.objects.create(event=event, participant=request.user)
        messages.success(request, f"Congratulations! You have successfully enrolled in '{event.title}'.")
    
    return redirect('event_detail', event_id=event.id)
# ---------------- CREATE EVENT ----------------
@login_required
def create_event(request):
    """Organizer ke liye naya event banane ka function with Category."""
    if hasattr(request.user, 'role') and request.user.role != 'organizer':
        messages.error(request, "Access Denied. Only organizers can create events.")
        return redirect('dashboard')

    if request.method == "POST":
        title = request.POST.get('title')
        description = request.POST.get('description')
        venue = request.POST.get('venue')
        datetime_val = request.POST.get('date') 
        capacity = request.POST.get('capacity')
        event_type = request.POST.get('event_type')
        category = request.POST.get('category') # Naya Category Field

        # Validation
        if not all([title, datetime_val, capacity, event_type, category]):
            messages.error(request, "Please fill in all required fields including Category.")
            return render(request, 'events/create_event.html')

        final_dt = parse_datetime(datetime_val)
        
        if not final_dt:
            messages.error(request, "Invalid Date/Time format.")
            return render(request, 'events/create_event.html')

        try:
            Event.objects.create(
                title=title,
                description=description,
                venue=venue if venue else "TBD",
                date=final_dt,
                capacity=int(capacity),
                event_type=event_type,
                category=category, # Save Category
                organizer=request.user,
                status='live'
            )
            messages.success(request, f"Event '{title}' created successfully!")
            return redirect('dashboard')
        except Exception as e:
            messages.error(request, f"Error saving event: {str(e)}")

    return render(request, 'events/create_event.html')

# ---------------- EDIT EVENT ----------------
@login_required
def edit_event(request, event_id):
    """Event update karne ka logic with Category update."""
    event = get_object_or_404(Event, id=event_id, organizer=request.user)
    
    if request.method == "POST":
        title = request.POST.get('title')
        venue = request.POST.get('venue')
        event_type = request.POST.get('event_type')
        capacity = request.POST.get('capacity')
        category = request.POST.get('category') # Update Category
        
        if title: event.title = title
        if venue: event.venue = venue
        if event_type: event.event_type = event_type 
        if category: event.category = category # Category sync
        if capacity: event.capacity = int(capacity)
        
        event.description = request.POST.get('description')

# --- Reschedule Logic: Yahan se event ki nayi date update hoti hai ---

        new_date_val = request.POST.get('date')
        if new_date_val:
            parsed_date = parse_datetime(new_date_val)
            if parsed_date:
                event.date = parsed_date

        try:
            event.save()
            messages.success(request, "Event updated successfully!")
            return redirect('dashboard')
        except Exception as e:
            messages.error(request, f"Update failed: {str(e)}")
        
    return render(request, 'events/edit_event.html', {'event': event})

# ---------------- VIEW PARTICIPANTS ----------------
@login_required
def view_participants(request, event_id):
    event = get_object_or_404(Event, id=event_id, organizer=request.user)
    participants = Enrollment.objects.filter(event=event).select_related('participant')
    return render(request, 'events/participants.html', {'event': event, 'participants': participants})

# ---------------- ENROLL EVENT ----------------
@login_required
def enroll_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    
    if hasattr(request.user, 'role') and request.user.role == 'organizer':
        messages.warning(request, "Organizers cannot enroll in events.")
        return redirect('dashboard')
    
    if event.status == 'cancelled' or event.is_past:
        messages.error(request, "Enrollment is not possible for this event.")
        return redirect('dashboard')

    already_enrolled = Enrollment.objects.filter(event=event, participant=request.user).exists()
    if already_enrolled:
        messages.info(request, "You are already enrolled.")
        return redirect('dashboard')

    if event.is_full:
        messages.error(request, "This event is full!")
        return redirect('dashboard')

    Enrollment.objects.create(event=event, participant=request.user)
    messages.success(request, f"Successfully enrolled in {event.title}!")
    return redirect('dashboard')

# ---------------- CANCEL EVENT ----------------
@login_required
def cancel_event(request, event_id):
    event = get_object_or_404(Event, id=event_id, organizer=request.user)
    if request.method == "POST":
        event.status = 'cancelled'
        event.save()
        messages.warning(request, "Event has been cancelled.")
        return redirect('dashboard')
    return render(request, 'events/cancel_confirm.html', {'event': event})

# ---------------- QR SYSTEM (TICKET & SCANNER) ----------------
@login_required
def generate_qr_ticket(request, enrollment_id):
    enrollment = get_object_or_404(Enrollment, id=enrollment_id, participant=request.user)
    qr_data = str(enrollment.qr_token)
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(qr_data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    qr_image_base64 = base64.b64encode(buffer.getvalue()).decode()

    return render(request, 'events/qr_ticket.html', {
        'enrollment': enrollment,
        'qr_image': qr_image_base64
    })

@login_required
def qr_scanner(request, event_id):
    event = get_object_or_404(Event, id=event_id, organizer=request.user)
    return render(request, 'events/qr_scanner.html', {'event': event})

@login_required
def mark_attendance(request, qr_token):
    if hasattr(request.user, 'role') and request.user.role != 'organizer':
        messages.error(request, "Unauthorized.")
        return redirect('dashboard')
        
    enrollment = get_object_or_404(Enrollment, qr_token=qr_token)
    if not enrollment.is_present:
        enrollment.is_present = True
        enrollment.checked_in_at = timezone.now()
        enrollment.save()
        messages.success(request, f"Attendance marked for {enrollment.participant.username}!")
    else:
        messages.info(request, "Already marked present.")
        
    return redirect('view_participants', event_id=enrollment.event.id)

# ---------------- EXPORT DATA ----------------
@login_required
def export_participants_csv(request, event_id):
    event = get_object_or_404(Event, id=event_id, organizer=request.user)
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{event.title}_participants.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Username', 'Email', 'Enrolled At', 'Status'])
    
    enrollments = Enrollment.objects.filter(event=event).select_related('participant')
    for e in enrollments:
        status = "Present" if e.is_present else "Absent"
        writer.writerow([e.participant.username, e.participant.email, e.enrolled_at, status])
        
    return response

# ---------------- PROFILE & OTHERS ----------------
@login_required
def edit_profile(request):
    if request.method == "POST":
        user = request.user
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        if email:
            user.email = email
        user.save()
        messages.success(request, "Your profile has been updated!")
        return redirect('dashboard')
    return render(request, 'profile.html')

@login_required
def reschedule_event(request, event_id):
    event = get_object_or_404(Event, id=event_id, organizer=request.user)
    
    if request.method == "POST":
        date_str = request.POST.get('date')
        time_str = request.POST.get('time')
        
        if date_str and time_str:
            combined_str = f"{date_str} {time_str}"
            new_dt = parse_datetime(combined_str)
            
            if new_dt:
                event.date = new_dt
                if event.status == 'cancelled':
                    event.status = 'live'
                
                event.save()
                messages.success(request, f"Event '{event.title}' has been rescheduled and is now Active!")
                return redirect('dashboard')
        
        messages.error(request, "Please provide both date and time.")
            
    return render(request, 'events/reschedule_event.html', {'event': event})

    # --- Custom Password Reset Function ---
def custom_password_reset(request):
    # Agar request POST hai (Form submit hua hai)
    if request.method == 'POST':
        email = request.POST.get('email')
        new_password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # 1. Check: Kya passwords match kar rahe hain?
        if new_password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return render(request, 'forget_password/custom_reset.html')

        # 2. Database se user dhoondna
        User = get_user_model()
        try:
            user = User.objects.get(email=email)
            
            # 3. Password update karna
            user.set_password(new_password)
            user.save()
            
            messages.success(request, "Password updated successfully! Please login.")
            
            # Yahan se redirect hoga
            return redirect('login') 
            
        except User.DoesNotExist:
            messages.error(request, "No account found with this email.")
            return render(request, 'forget_password/custom_reset.html')
    
    # Agar request GET hai (Page load ho raha hai)
    return render(request, 'forget_password/custom_reset.html')

# ---------------- MY TICKETS (PARTICIPANT VIEW) ----------------
@login_required
def my_tickets(request):
    # Participant View: User ne jin events mein enroll kiya hai unki list aur tickets dikhane ke liye
    user_tickets = Enrollment.objects.filter(participant=request.user).order_by('-enrolled_at')
    
    return render(request, 'events/my_tickets.html', {'tickets': user_tickets})


# attendence marking ke liye view

@login_required
def mark_attendance(request, qr_token):
    # Attendance Logic: QR scan hone par participant ki hazri lagane ke liye
    enrollment = get_object_or_404(Enrollment, qr_token=qr_token)
    
    # Security Check: Sirf is event ka organizer hi attendance mark kar sakta hai
    if enrollment.event.organizer != request.user:
        messages.error(request, "Unauthorized! Only the event organizer can scan this QR.")
        return redirect('dashboard')

    if enrollment.attended:
        messages.warning(request, f"Attendance already marked for {enrollment.participant.username}.")
    else:
        # Success: Attendance mark karna
        enrollment.attended = True
        enrollment.save()
        messages.success(request, f"Success! Attendance marked for {enrollment.participant.username}.")

    return redirect('event_participants', event_id=enrollment.event.id)

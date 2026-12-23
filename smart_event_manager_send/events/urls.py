from django.urls import path
from . import views
# auth_views ki ab zaroorat nahi hai agar aap custom logic use kar rahe hain
# lekin agar kisi aur file mein use ho raha hai to isay rehne dein

urlpatterns = [
    # ---------------- DASHBOARD ----------------
    path('dashboard/', views.dashboard, name='dashboard'),

    # ---------------- CUSTOM PASSWORD RESET (NEW) ----------------
    path('password_reset/', views.custom_password_reset, name='password_reset'),

    # ---------------- EVENT MANAGEMENT ----------------
    path('create/', views.create_event, name='create_event'),
    path('event/<int:event_id>/', views.event_detail, name='event_detail'),
    path('edit/<int:event_id>/', views.edit_event, name='edit_event'),
    path('reschedule/<int:event_id>/', views.reschedule_event, name='reschedule_event'),
    path('cancel/<int:event_id>/', views.cancel_event, name='cancel_event'),
    path('participants/<int:event_id>/', views.view_participants, name='event_participants'),
    path('enroll/<int:event_id>/', views.enroll_event, name='enroll_event'),

    # ---------------- PROFILE ----------------
    path('profile/', views.edit_profile, name='profile'),

    # ---------------- QR & ATTENDANCE SYSTEM ----------------
    path('ticket/<int:enrollment_id>/', views.generate_qr_ticket, name='qr_ticket'),
    path('scan/<int:event_id>/', views.qr_scanner, name='qr_scanner'),
    path('mark-attendance/<str:qr_token>/', views.mark_attendance, name='mark_attendance'),
    path('export-csv/<int:event_id>/', views.export_participants_csv, name='export_participants_csv'),

    # URL Routing: Button click hone par 'enroll_in_event' function ko trigger karne ke liye path
    path('event/<int:event_id>/enroll/', views.enroll_in_event, name='enroll_in_event'),

    # URL Routing: User ke personal tickets page ka rasta
    path('my-tickets/', views.my_tickets, name='my_tickets'),

    # Attendance URL: Scan hone par is raste se attendance process hogi
    path('attendance/mark/<str:qr_token>/', views.mark_attendance, name='mark_attendance'),
]
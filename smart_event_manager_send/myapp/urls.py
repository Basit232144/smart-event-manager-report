from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboards
    # Hum sirf 'dashboard' rakhenge kyunki view function khud decide karta hai 
    # ke organizer ko kya dikhana hai aur participant ko kya.
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # Event Operations
    path('event/<int:event_id>/', views.event_detail_view, name='event_detail'),
    path('event/<int:event_id>/enroll/', views.enroll_event, name='enroll_event'),

    # --- Naya Profile Path (Pro Feature) ---
    path('profile/', views.profile_view, name='profile'),
]
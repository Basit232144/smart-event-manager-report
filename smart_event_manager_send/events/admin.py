from django.contrib import admin
from .models import Event, Enrollment

# ---------------- Tabular Inline for Enrollments ----------------
class EnrollmentInline(admin.TabularInline):
    """Event ke andar hi participants ki list dikhanay ke liye"""
    model = Enrollment
    extra = 0 # Extra khali rows nahi dikhayega
    readonly_fields = ('participant', 'enrolled_at') # View only access
    can_delete = True

# ---------------- Event Admin ----------------
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    # Admin list view mein kya columns hon
    list_display = ('title', 'organizer', 'event_type', 'date', 'capacity', 'enrolled_count_display')
    
    # Filtering options
    list_filter = ('event_type', 'date', 'organizer')
    
    # Search functionality
    search_fields = ('title', 'description', 'organizer__email')
    
    # Event edit page par participants ki list inline dikhayega
    inlines = [EnrollmentInline]

    # Custom column for count in list view
    def enrolled_count_display(self, obj):
        return f"{obj.enrolled_count} / {obj.capacity}"
    enrolled_count_display.short_description = 'Status (Filled/Total)'

# ---------------- Enrollment Admin ----------------
@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('event', 'participant', 'enrolled_at')
    list_filter = ('enrolled_at', 'event')
    search_fields = ('event__title', 'participant__email')
import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone

class Event(models.Model):
    # --- CHOICES ---
    EVENT_TYPE_CHOICES = (
        ('free', 'Free'),
        ('paid', 'Paid'),
    )

    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('live', 'Live'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )

    # NEW: Category Choices
    CATEGORY_CHOICES = (
        ('workshop', 'Workshop'),
        ('seminar', 'Seminar'),
        ('conference', 'Conference'),
        ('meetup', 'Meetup'),
        ('sports', 'Sports'),
        ('concert', 'Concert'),
        ('other', 'Other'),
    )

    # --- FIELDS ---
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    
    venue = models.CharField(
        max_length=255, 
        default="Online / TBD", 
        help_text="Event kahan ho raha hai? (e.g. Hall Name, City, or Link)"
    )
    
    date = models.DateTimeField() 
    capacity = models.PositiveIntegerField()
    
    event_type = models.CharField(
        max_length=10, 
        choices=EVENT_TYPE_CHOICES, 
        default='free'
    )

    # NEW: Category Field
    category = models.CharField(
        max_length=20, 
        choices=CATEGORY_CHOICES, 
        default='other'
    )
    
    status = models.CharField(
        max_length=10, 
        choices=STATUS_CHOICES, 
        default='live' 
    )
    
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='organized_events'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']
        verbose_name = "Event"
        verbose_name_plural = "Events"

    def __str__(self):
        return self.title

    # --- STATUS PROPERTIES FOR FRONTEND ---

    @property
    def is_past(self):
        return self.date < timezone.now()

    @property
    def is_cancelled(self):
        """Asaan check for templates"""
        return self.status == 'cancelled'

    @property
    def is_finished(self):
        return self.status == 'completed' or self.is_past

    @property
    def is_live(self):
        now = timezone.now()
        live_window = self.date + timezone.timedelta(hours=2)
        # Cancelled event kabhi live nahi ho sakta
        return self.date <= now <= live_window and self.status != 'cancelled'

    @property
    def is_upcoming(self):
        return self.date > timezone.now() and self.status != 'cancelled'

    @property
    def current_status_label(self):
        """Frontend par status badge ka text handle karne ke liye"""
        if self.status == 'cancelled':
            return 'Cancelled'
        if self.is_past:
            return 'Past'
        if self.is_live:
            return 'Live'
        return 'Upcoming'

    # --- SEATING & ENROLLMENT ---

    @property
    def enrolled_count(self):
        return self.enrollments.count()

    @property
    def remaining_seats(self):
        return max(0, self.capacity - self.enrolled_count)

    @property
    def is_full(self):
        return self.enrolled_count >= self.capacity


class Enrollment(models.Model):
    event = models.ForeignKey(
        Event, 
        on_delete=models.CASCADE, 
        related_name='enrollments'
    )
    participant = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='my_enrollments'
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)

    qr_token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    is_present = models.BooleanField(default=False)
    checked_in_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('event', 'participant')
        verbose_name = "Enrollment"
        verbose_name_plural = "Enrollments"

    def __str__(self):
        return f"{self.participant.email} - {self.event.title}"

    # --- ADDED: Mark Attendance Helper (Srf ye add kiya hai) ---
    def mark_as_present(self):
        """Manual scan ya logic ke liye helper method"""
        if not self.is_present:
            self.is_present = True
            self.checked_in_at = timezone.now()
            self.save()
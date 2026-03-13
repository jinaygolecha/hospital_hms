"""Booking models for HMS."""
from django.db import models
from django.utils import timezone

from accounts.models import User


class AvailabilitySlot(models.Model):
    """Doctor availability slot."""
    doctor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='availability_slots',
        limit_choices_to={'role': User.Role.DOCTOR},
    )
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_booked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date', 'start_time']
        unique_together = [['doctor', 'date', 'start_time']]
        indexes = [
            models.Index(fields=['doctor', 'date', 'is_booked']),
        ]

    def __str__(self):
        return f"{self.doctor.name} - {self.date} {self.start_time}-{self.end_time}"

    @property
    def time_range(self):
        return f"{self.start_time.strftime('%H:%M')} - {self.end_time.strftime('%H:%M')}"


class Booking(models.Model):
    """Appointment booking."""
    class Status(models.TextChoices):
        CONFIRMED = 'confirmed', 'Confirmed'
        CANCELLED = 'cancelled', 'Cancelled'
        COMPLETED = 'completed', 'Completed'

    doctor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='doctor_bookings',
    )
    patient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='patient_bookings',
    )
    slot = models.OneToOneField(
        AvailabilitySlot,
        on_delete=models.CASCADE,
        related_name='booking',
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.CONFIRMED,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['doctor', 'status']),
            models.Index(fields=['patient', 'status']),
        ]

    def __str__(self):
        return f"{self.patient.name} -> Dr. {self.doctor.name} @ {self.slot.date} {self.slot.start_time}"

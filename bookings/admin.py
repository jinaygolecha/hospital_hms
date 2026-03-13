"""Admin for bookings app."""
from django.contrib import admin
from .models import AvailabilitySlot, Booking


@admin.register(AvailabilitySlot)
class AvailabilitySlotAdmin(admin.ModelAdmin):
    list_display = ['doctor', 'date', 'start_time', 'end_time', 'is_booked']
    list_filter = ['is_booked', 'date', 'doctor']
    search_fields = ['doctor__name']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['patient', 'doctor', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['patient__name', 'doctor__name']
    date_hierarchy = 'created_at'

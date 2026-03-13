"""Send appointment reminders for appointments happening tomorrow."""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta

from bookings.models import Booking


class Command(BaseCommand):
    help = 'Send reminder emails for appointments 24 hours ahead'

    def handle(self, *args, **options):
        tomorrow = timezone.localdate() + timedelta(days=1)
        bookings = Booking.objects.filter(
            status=Booking.Status.CONFIRMED,
            slot__date=tomorrow,
        ).select_related('patient', 'doctor', 'slot')
        sent = 0
        for b in bookings:
            try:
                from services.email_service import send_appointment_reminder
                if send_appointment_reminder(b):
                    sent += 1
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'Failed for booking {b.id}: {e}'))
        self.stdout.write(self.style.SUCCESS(f'Sent {sent} reminder(s) for {tomorrow}'))

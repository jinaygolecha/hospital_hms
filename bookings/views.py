"""Booking views for patients."""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.generic import ListView
from django.db import transaction
from django.utils import timezone

from accounts.decorators import patient_required
from accounts.models import User
from .models import AvailabilitySlot, Booking
from .forms import BookAppointmentForm
from services.email_service import send_booking_confirmation
try:
    from calendar_integration.google_calendar_service import create_calendar_events
except ImportError:
    from calendar_integration.services import create_calendar_events


@patient_required
def patient_dashboard(request):
    """Patient dashboard - doctors with filter, upcoming and past bookings."""
    specialization = request.GET.get('specialization', '')
    qs = User.objects.filter(role=User.Role.DOCTOR).select_related('doctor_profile').order_by('name')
    if specialization:
        qs = qs.filter(doctor_profile__specialization__icontains=specialization)
    doctors = qs
    specializations = list(
        User.objects.filter(role=User.Role.DOCTOR)
        .exclude(doctor_profile__specialization='')
        .values_list('doctor_profile__specialization', flat=True)
        .distinct()
    )
    specializations = [s for s in specializations if s]
    today = timezone.localdate()
    my_bookings = Booking.objects.filter(
        patient=request.user,
        status=Booking.Status.CONFIRMED,
        slot__date__gte=today,
    ).select_related('doctor', 'slot').order_by('slot__date', 'slot__start_time')
    past_bookings = Booking.objects.filter(
        patient=request.user,
        slot__date__lt=today,
    ).select_related('doctor', 'slot').order_by('-slot__date')[:5]
    return render(request, 'bookings/patient_dashboard.html', {
        'doctors': doctors,
        'my_bookings': my_bookings,
        'past_bookings': past_bookings,
        'specializations': specializations,
    })


@patient_required
def doctor_availability(request, doctor_id):
    """View available slots for a doctor."""
    doctor = get_object_or_404(User, id=doctor_id, role=User.Role.DOCTOR)
    slots = AvailabilitySlot.objects.filter(
        doctor=doctor,
        is_booked=False,
        date__gte=timezone.localdate(),
    ).order_by('date', 'start_time')
    return render(request, 'bookings/doctor_availability.html', {
        'doctor': doctor,
        'slots': slots,
    })


@patient_required
def book_appointment(request, slot_id):
    """Book an appointment with transaction."""
    slot = get_object_or_404(
        AvailabilitySlot,
        id=slot_id,
        is_booked=False,
        date__gte=timezone.localdate(),
    )

    if request.method == 'POST':
        form = BookAppointmentForm(request.POST)
        if form.is_valid():
            booking = None
            try:
                with transaction.atomic():
                    slot = AvailabilitySlot.objects.select_for_update().get(
                        id=slot_id,
                        is_booked=False,
                        date__gte=timezone.localdate(),
                    )
                    slot.is_booked = True
                    slot.save()
                    booking = Booking.objects.create(
                        doctor=slot.doctor,
                        patient=request.user,
                        slot=slot,
                        status=Booking.Status.CONFIRMED,
                    )
            except AvailabilitySlot.DoesNotExist:
                messages.error(request, 'This slot has already been booked.')
                return redirect('bookings:doctor_availability', doctor_id=slot.doctor_id)

            try:
                send_booking_confirmation(booking)
            except Exception as e:
                messages.warning(request, f'Confirmation email could not be sent: {e}')

            try:
                create_calendar_events(slot.doctor, request.user, slot)
            except Exception as e:
                messages.warning(request, f'Calendar sync could not be completed: {e}')

            messages.success(request, 'Appointment booked successfully!')
            return redirect('bookings:patient_dashboard')
    else:
        form = BookAppointmentForm()

    return render(request, 'bookings/book_appointment.html', {
        'slot': slot,
        'form': form,
    })


class BookingListView(ListView):
    """List patient's bookings."""
    model = Booking
    template_name = 'bookings/booking_list.html'
    context_object_name = 'bookings'
    paginate_by = 10

    def get_queryset(self):
        return Booking.objects.filter(patient=self.request.user).select_related('doctor', 'slot').order_by('-created_at')

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_patient:
            return redirect('accounts:login')
        return super().dispatch(request, *args, **kwargs)

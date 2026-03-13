"""Doctor views - availability management and booking list."""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.utils import timezone

from accounts.decorators import doctor_required
from accounts.models import User
from .forms import AvailabilitySlotForm
from bookings.models import AvailabilitySlot, Booking


@doctor_required
def doctor_dashboard(request):
    """Doctor dashboard with today's appointments, upcoming, and KPIs."""
    today = timezone.localdate()
    bookings = Booking.objects.filter(
        doctor=request.user,
        status=Booking.Status.CONFIRMED,
        slot__date__gte=today,
    ).select_related('patient', 'slot').order_by('slot__date', 'slot__start_time')[:15]
    today_bookings = [b for b in bookings if b.slot.date == today]
    upcoming_bookings = [b for b in bookings if b.slot.date > today][:10]
    total_patients = Booking.objects.filter(doctor=request.user).values('patient').distinct().count()
    return render(request, 'doctors/dashboard.html', {
        'bookings': bookings,
        'today_bookings': today_bookings,
        'upcoming_bookings': upcoming_bookings,
        'total_patients': total_patients,
        'appointments_today': len(today_bookings),
    })


class SlotListView(ListView):
    """List doctor's availability slots."""
    model = AvailabilitySlot
    template_name = 'doctors/slot_list.html'
    context_object_name = 'slots'
    paginate_by = 20

    def get_queryset(self):
        return AvailabilitySlot.objects.filter(doctor=self.request.user).order_by('date', 'start_time')

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_doctor:
            messages.error(request, 'Access denied.')
            return redirect('accounts:login')
        return super().dispatch(request, *args, **kwargs)


class SlotCreateView(CreateView):
    """Create availability slot."""
    model = AvailabilitySlot
    form_class = AvailabilitySlotForm
    template_name = 'doctors/slot_form.html'
    success_url = reverse_lazy('doctors:slot_list')

    def form_valid(self, form):
        form.instance.doctor = self.request.user
        return super().form_valid(form)

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_doctor:
            return redirect('accounts:login')
        return super().dispatch(request, *args, **kwargs)


class SlotUpdateView(UpdateView):
    """Edit availability slot."""
    model = AvailabilitySlot
    form_class = AvailabilitySlotForm
    template_name = 'doctors/slot_form.html'
    context_object_name = 'slot'
    success_url = reverse_lazy('doctors:slot_list')

    def get_queryset(self):
        return AvailabilitySlot.objects.filter(doctor=self.request.user)

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_doctor:
            return redirect('accounts:login')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        if form.instance.is_booked:
            messages.error(self.request, 'Cannot edit a booked slot.')
            return redirect('doctors:slot_list')
        return super().form_valid(form)


class SlotDeleteView(DeleteView):
    """Delete availability slot."""
    model = AvailabilitySlot
    template_name = 'doctors/slot_confirm_delete.html'
    context_object_name = 'slot'
    success_url = reverse_lazy('doctors:slot_list')

    def get_queryset(self):
        return AvailabilitySlot.objects.filter(doctor=self.request.user)

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_doctor:
            return redirect('accounts:login')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        if self.object.is_booked:
            messages.error(self.request, 'Cannot delete a booked slot.')
            return redirect('doctors:slot_list')
        return super().form_valid(form)

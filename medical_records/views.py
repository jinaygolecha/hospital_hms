"""Views for medical records. Doctors manage; patients view read-only."""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.generic import ListView, CreateView, UpdateView, DetailView
from django.urls import reverse_lazy
from django.utils import timezone

from accounts.decorators import doctor_required, patient_required
from accounts.models import User
from bookings.models import Booking
from .models import PatientMedicalRecord
from .forms import PatientMedicalRecordForm


def _doctor_has_booked_patient(doctor, patient):
    """Check if doctor has any booking with this patient."""
    return Booking.objects.filter(doctor=doctor, patient=patient).exists()


@doctor_required
def doctor_patient_list(request):
    """List patients who have booked with this doctor."""
    patient_ids = Booking.objects.filter(doctor=request.user).values_list(
        'patient_id', flat=True
    ).distinct()
    patients = User.objects.filter(id__in=patient_ids, role=User.Role.PATIENT).order_by('name')
    return render(request, 'medical_records/doctor_patient_list.html', {
        'patients': patients,
    })


@doctor_required
def patient_records_list(request, patient_id):
    """List medical records for a patient (doctor view)."""
    patient = get_object_or_404(User, id=patient_id, role=User.Role.PATIENT)
    if not _doctor_has_booked_patient(request.user, patient):
        messages.error(request, 'You can only view records of patients who have booked with you.')
        return redirect('medical_records:doctor_patient_list')
    records = PatientMedicalRecord.objects.filter(
        patient=patient, doctor=request.user
    ).order_by('-visit_date')
    return render(request, 'medical_records/patient_records_list.html', {
        'patient': patient,
        'records': records,
    })


class RecordCreateView(CreateView):
    """Create medical record (doctor only)."""
    model = PatientMedicalRecord
    form_class = PatientMedicalRecordForm
    template_name = 'medical_records/record_form.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_doctor:
            return redirect('accounts:login')
        patient = get_object_or_404(User, id=kwargs['patient_id'], role=User.Role.PATIENT)
        if not _doctor_has_booked_patient(request.user, patient):
            messages.error(request, 'Access denied. You can only add records for patients who booked with you.')
            return redirect('medical_records:doctor_patient_list')
        return super().dispatch(request, *args, **kwargs)

    def get_initial(self):
        patient = get_object_or_404(User, id=self.kwargs['patient_id'], role=User.Role.PATIENT)
        return {
            'patient': patient,
            'doctor': self.request.user,
            'visit_date': timezone.now(),
        }

    def form_valid(self, form):
        patient = get_object_or_404(User, id=self.kwargs['patient_id'], role=User.Role.PATIENT)
        form.instance.patient = patient
        form.instance.doctor = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['patient'] = get_object_or_404(User, id=self.kwargs['patient_id'], role=User.Role.PATIENT)
        return ctx

    def get_success_url(self):
        return reverse_lazy('medical_records:patient_records_list', kwargs={
            'patient_id': self.kwargs['patient_id'],
        })


class RecordUpdateView(UpdateView):
    """Edit medical record (doctor only)."""
    model = PatientMedicalRecord
    form_class = PatientMedicalRecordForm
    template_name = 'medical_records/record_form.html'
    context_object_name = 'record'

    def get_queryset(self):
        return PatientMedicalRecord.objects.filter(doctor=self.request.user)

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_doctor:
            return redirect('accounts:login')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['patient'] = self.object.patient
        return ctx

    def get_success_url(self):
        return reverse_lazy('medical_records:patient_records_list', kwargs={
            'patient_id': self.object.patient_id,
        })


@patient_required
def patient_medical_history(request):
    """Patient's read-only medical history across all doctors."""
    records = PatientMedicalRecord.objects.filter(
        patient=request.user
    ).select_related('doctor').order_by('-visit_date')
    return render(request, 'medical_records/patient_medical_history.html', {
        'records': records,
    })

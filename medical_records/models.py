"""Medical records models for HMS."""
from django.db import models
from django.conf import settings

from accounts.models import User


class PatientMedicalRecord(models.Model):
    """Patient medical record created by a doctor during/after a visit."""
    patient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='medical_records',
        limit_choices_to={'role': User.Role.PATIENT},
    )
    doctor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_medical_records',
        limit_choices_to={'role': User.Role.DOCTOR},
    )
    diagnosis = models.TextField(blank=True)
    prescription = models.FileField(upload_to='prescriptions/%Y/%m/', blank=True, null=True)
    notes = models.TextField(blank=True)
    visit_date = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-visit_date']
        indexes = [
            models.Index(fields=['doctor', 'visit_date']),
            models.Index(fields=['patient', 'visit_date']),
        ]

    def __str__(self):
        return f"{self.patient.name} - {self.visit_date.date()} (Dr. {self.doctor.name})"

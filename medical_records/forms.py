"""Forms for medical records."""
from django import forms
from .models import PatientMedicalRecord


class PatientMedicalRecordForm(forms.ModelForm):
    """Form for creating/editing medical records."""

    class Meta:
        model = PatientMedicalRecord
        fields = ['diagnosis', 'prescription', 'notes', 'visit_date']
        widgets = {
            'visit_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'diagnosis': forms.Textarea(attrs={'rows': 4}),
            'notes': forms.Textarea(attrs={'rows': 4}),
        }

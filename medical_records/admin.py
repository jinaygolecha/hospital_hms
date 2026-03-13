"""Admin for medical records."""
from django.contrib import admin
from .models import PatientMedicalRecord


@admin.register(PatientMedicalRecord)
class PatientMedicalRecordAdmin(admin.ModelAdmin):
    list_display = ['patient', 'doctor', 'visit_date', 'created_at']
    list_filter = ['doctor', 'visit_date']
    search_fields = ['patient__name', 'diagnosis', 'notes']
    date_hierarchy = 'visit_date'

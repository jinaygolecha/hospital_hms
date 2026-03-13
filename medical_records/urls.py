"""URLs for medical records."""
from django.urls import path
from . import views

app_name = 'medical_records'

urlpatterns = [
    path('doctor/patients/', views.doctor_patient_list, name='doctor_patient_list'),
    path('doctor/patients/<int:patient_id>/records/', views.patient_records_list, name='patient_records_list'),
    path('doctor/patients/<int:patient_id>/records/add/', views.RecordCreateView.as_view(), name='record_create'),
    path('doctor/records/<int:pk>/edit/', views.RecordUpdateView.as_view(), name='record_edit'),
    path('patient/history/', views.patient_medical_history, name='patient_medical_history'),
]

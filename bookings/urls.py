"""URLs for bookings app."""
from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    path('', views.patient_dashboard, name='patient_dashboard'),
    path('doctor/<int:doctor_id>/', views.doctor_availability, name='doctor_availability'),
    path('book/<int:slot_id>/', views.book_appointment, name='book_appointment'),
    path('my-bookings/', views.BookingListView.as_view(), name='booking_list'),
]

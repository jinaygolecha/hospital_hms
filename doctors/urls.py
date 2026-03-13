"""URLs for doctors app."""
from django.urls import path
from . import views

app_name = 'doctors'

urlpatterns = [
    path('', views.doctor_dashboard, name='dashboard'),
    path('slots/', views.SlotListView.as_view(), name='slot_list'),
    path('slots/create/', views.SlotCreateView.as_view(), name='slot_create'),
    path('slots/<int:pk>/edit/', views.SlotUpdateView.as_view(), name='slot_edit'),
    path('slots/<int:pk>/delete/', views.SlotDeleteView.as_view(), name='slot_delete'),
]

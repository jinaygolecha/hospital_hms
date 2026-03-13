"""URLs for calendar integration."""
from django.urls import path
from . import views

app_name = 'calendar_integration'

urlpatterns = [
    path('connect/', views.calendar_connect, name='connect'),
    path('callback/', views.calendar_callback, name='callback'),
]

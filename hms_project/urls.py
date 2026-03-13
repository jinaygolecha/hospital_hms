"""HMS URL Configuration."""
from django.contrib import admin
from django.urls import path, include

from accounts.views import admin_dashboard
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('admin-dashboard/', admin_dashboard, name='admin_dashboard'),
    path('', include('accounts.urls')),
    path('doctors/', include('doctors.urls')),
    path('bookings/', include('bookings.urls')),
    path('medical/', include('medical_records.urls')),
    path('calendar/', include('calendar_integration.urls')),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

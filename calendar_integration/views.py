"""Calendar OAuth connect/callback views."""
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from . import google_calendar_service
from .models import GoogleCalendarToken


@login_required
def calendar_connect(request):
    """Redirect to Google OAuth consent."""
    url = google_calendar_service.get_authorization_url(request)
    if not url:
        messages.error(request, 'Google Calendar is not configured.')
        return redirect('accounts:landing')
    return redirect(url)


@login_required
def calendar_callback(request):
    """OAuth callback - save tokens and redirect back."""
    success = google_calendar_service.save_tokens_from_callback(request)
    if success:
        messages.success(request, 'Google Calendar connected successfully.')
    else:
        messages.error(request, 'Could not connect Google Calendar.')
    if request.user.is_doctor:
        return redirect('doctors:dashboard')
    return redirect('bookings:patient_dashboard')

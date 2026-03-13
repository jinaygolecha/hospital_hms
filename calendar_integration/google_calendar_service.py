"""Google Calendar API integration with OAuth2."""
import os
from datetime import datetime
from django.conf import settings

try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import Flow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    _GOOGLE_AVAILABLE = True
except ImportError:
    Credentials = Flow = Request = build = HttpError = None
    _GOOGLE_AVAILABLE = False

SCOPES = ['https://www.googleapis.com/auth/calendar.events']
REDIRECT_URI_PATH = '/calendar/callback/'


def get_flow():
    """Build OAuth flow. Requires GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET in settings/env."""
    if not _GOOGLE_AVAILABLE:
        return None
    client_id = getattr(settings, 'GOOGLE_CLIENT_ID', None) or os.getenv('GOOGLE_CLIENT_ID')
    client_secret = getattr(settings, 'GOOGLE_CLIENT_SECRET', None) or os.getenv('GOOGLE_CLIENT_SECRET')
    if not client_id or not client_secret:
        return None
    flow = Flow.from_client_config(
        {
            'web': {
                'client_id': client_id,
                'client_secret': client_secret,
                'auth_uri': 'https://accounts.google.com/o/oauth2/auth',
                'token_uri': 'https://oauth2.googleapis.com/token',
                'redirect_uris': [],
            }
        },
        scopes=SCOPES,
    )
    return flow


def get_authorization_url(request):
    """Return auth URL for user to grant calendar access."""
    flow = get_flow()
    if not flow:
        return None
    base_uri = request.build_absolute_uri('/')[:-1]
    flow.redirect_uri = base_uri + REDIRECT_URI_PATH
    authorization_url, _ = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true',
        prompt='consent',
    )
    return authorization_url


def save_tokens_from_callback(request):
    """Handle OAuth callback, fetch tokens, store for user. Returns success bool."""
    from .models import GoogleCalendarToken
    flow = get_flow()
    if not flow:
        return False
    base_uri = request.build_absolute_uri('/')[:-1]
    flow.redirect_uri = base_uri + REDIRECT_URI_PATH
    try:
        flow.fetch_token(authorization_response=request.build_absolute_uri())
        creds = flow.credentials
        user = request.user
        existing = GoogleCalendarToken.objects.filter(user=user).first()
        refresh = creds.refresh_token
        if not refresh and existing:
            refresh = existing.refresh_token
        GoogleCalendarToken.objects.update_or_create(
            user=user,
            defaults={
                'access_token': creds.token or '',
                'refresh_token': refresh or '',
                'token_expiry': creds.expiry,
            },
        )
        return True
    except Exception:
        return False


def get_credentials_for_user(user):
    """Return valid Credentials for user, refreshing if needed."""
    if not _GOOGLE_AVAILABLE:
        return None
    from .models import GoogleCalendarToken
    try:
        token = GoogleCalendarToken.objects.get(user=user)
    except GoogleCalendarToken.DoesNotExist:
        return None
    if not token.refresh_token:
        return None
    creds = Credentials(
        token=token.access_token or None,
        refresh_token=token.refresh_token,
        token_uri='https://oauth2.googleapis.com/token',
        client_id=getattr(settings, 'GOOGLE_CLIENT_ID', None) or os.getenv('GOOGLE_CLIENT_ID'),
        client_secret=getattr(settings, 'GOOGLE_CLIENT_SECRET', None) or os.getenv('GOOGLE_CLIENT_SECRET'),
        scopes=SCOPES,
        expiry=token.token_expiry,
    )
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        token.access_token = creds.token
        token.token_expiry = creds.expiry
        token.save(update_fields=['access_token', 'token_expiry', 'updated_at'])
    return creds


def create_calendar_event_for_user(user, doctor_name, slot, description='Hospital consultation'):
    """Create a single calendar event for a user. Returns True on success."""
    if not _GOOGLE_AVAILABLE:
        return False
    creds = get_credentials_for_user(user)
    if not creds:
        return False
    try:
        service = build('calendar', 'v3', credentials=creds)
        start_dt = datetime.combine(slot.date, slot.start_time)
        end_dt = datetime.combine(slot.date, slot.end_time)
        event = {
            'summary': f'Appointment with Dr {doctor_name}',
            'description': description,
            'start': {'dateTime': start_dt.isoformat() + 'Z', 'timeZone': 'UTC'},
            'end': {'dateTime': end_dt.isoformat() + 'Z', 'timeZone': 'UTC'},
        }
        service.events().insert(calendarId='primary', body=event).execute()
        return True
    except HttpError:
        return False
    except Exception:
        return False


def create_calendar_events(doctor, patient, slot):
    """
    Create calendar events for doctor and patient when both have connected Google Calendar.
    Uses stored OAuth tokens. Booking succeeds even if this fails.
    """
    if not getattr(settings, 'GOOGLE_CALENDAR_ENABLED', False):
        return True
    doctor_ok = create_calendar_event_for_user(doctor, doctor.name, slot)
    patient_ok = create_calendar_event_for_user(patient, doctor.name, slot)
    return doctor_ok or patient_ok

"""Google Calendar integration for creating appointment events."""
from datetime import datetime
from django.conf import settings


def create_calendar_events(doctor, patient, slot):
    """
    Create calendar events for doctor and patient.
    Requires Google Calendar API credentials and OAuth tokens in production.
    For local development, this is a no-op when GOOGLE_CALENDAR_ENABLED is False.
    """
    if not getattr(settings, 'GOOGLE_CALENDAR_ENABLED', False):
        return True

    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        from googleapiclient.errors import HttpError

        # In production, credentials would be stored per user
        # For local testing, we skip if no credentials
        if not hasattr(doctor, 'calendar_credentials') or not doctor.calendar_credentials:
            return True  # Skip gracefully

        start_dt = datetime.combine(slot.date, slot.start_time)
        end_dt = datetime.combine(slot.date, slot.end_time)
        start_rfc = start_dt.strftime('%Y-%m-%dT%H:%M:%S')
        end_rfc = end_dt.strftime('%Y-%m-%dT%H:%M:%S')

        event = {
            'summary': f'Appointment with Dr {doctor.name}',
            'description': 'Hospital appointment',
            'start': {'dateTime': start_rfc, 'timeZone': 'UTC'},
            'end': {'dateTime': end_rfc, 'timeZone': 'UTC'},
        }

        service = build('calendar', 'v3', credentials=doctor.calendar_credentials)
        service.events().insert(calendarId='primary', body=event).execute()

        # Create for patient if they have credentials
        if hasattr(patient, 'calendar_credentials') and patient.calendar_credentials:
            service = build('calendar', 'v3', credentials=patient.calendar_credentials)
            event['summary'] = f'Appointment with Dr {doctor.name}'
            service.events().insert(calendarId='primary', body=event).execute()

        return True
    except Exception:
        return False

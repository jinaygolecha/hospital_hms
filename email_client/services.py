"""Email client - calls serverless Lambda endpoint."""
import requests
from django.conf import settings


def send_email_via_lambda(email_type: str, **kwargs) -> bool:
    """
    Send email via Lambda endpoint.
    Returns True if successful, False otherwise.
    """
    url = getattr(settings, 'EMAIL_SERVICE_URL', 'http://localhost:3000/dev/send_email')
    payload = {'type': email_type, **kwargs}
    try:
        response = requests.post(url, json=payload, timeout=10)
        return response.status_code == 200
    except requests.RequestException:
        return False


def send_welcome_email(email: str, name: str) -> bool:
    """Send SIGNUP_WELCOME email."""
    return send_email_via_lambda('SIGNUP_WELCOME', email=email, name=name)


def send_booking_confirmation(email: str, name: str, doctor_name: str, date: str, time: str) -> bool:
    """Send BOOKING_CONFIRMATION email."""
    return send_email_via_lambda(
        'BOOKING_CONFIRMATION',
        email=email,
        name=name,
        doctor_name=doctor_name,
        date=date,
        time=time,
    )

"""Email service with HTML templates. Uses Django SMTP; Lambda as optional fallback."""
import logging
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags

logger = logging.getLogger(__name__)

HOSPITAL_NAME = getattr(settings, 'HOSPITAL_NAME', 'HMS Hospital')
HOSPITAL_ADDRESS = getattr(settings, 'HOSPITAL_ADDRESS', '123 Medical Center, City')
USE_LAMBDA_FALLBACK = getattr(settings, 'EMAIL_USE_LAMBDA_FALLBACK', False)


def _lambda_fallback(email_type, **kwargs):
    """Optional fallback to Lambda endpoint."""
    return _fallback_to_lambda(email_type, **kwargs)


def _send_html_email(to_email, subject, html_content):
    """Send HTML email via Django backend. Returns True on success."""
    try:
        text_content = strip_tags(html_content)
        msg = EmailMultiAlternatives(subject, text_content, None, [to_email])
        msg.attach_alternative(html_content, 'text/html')
        msg.send(fail_silently=False)
        return True
    except Exception as e:
        logger.warning('Email send failed: %s', e)
        return False


def _fallback_to_lambda(email_type, **kwargs):
    """Call Lambda email endpoint as fallback."""
    if not USE_LAMBDA_FALLBACK:
        return False
    try:
        from email_client.services import send_email_via_lambda
        payload = {'type': email_type, 'email': kwargs.get('email'), **kwargs}
        return send_email_via_lambda(email_type, **{k: v for k, v in kwargs.items()})
    except Exception:
        return False


def send_welcome(user):
    """Send welcome email on signup."""
    html = render_to_string('emails/welcome_email.html', {
        'name': user.name,
        'hospital_name': HOSPITAL_NAME,
    })
    ok = _send_html_email(user.email, f'Welcome to {HOSPITAL_NAME}', html)
    if not ok:
        _lambda_fallback('SIGNUP_WELCOME', email=user.email, name=user.name)
    return ok


def send_booking_confirmation(booking):
    """Send appointment confirmation email."""
    slot = booking.slot
    html = render_to_string('emails/booking_confirmation.html', {
        'patient_name': booking.patient.name,
        'doctor_name': booking.doctor.name,
        'date': slot.date,
        'time': f"{slot.start_time.strftime('%H:%M')} - {slot.end_time.strftime('%H:%M')}",
        'hospital_name': HOSPITAL_NAME,
        'hospital_address': HOSPITAL_ADDRESS,
    })
    ok = _send_html_email(
        booking.patient.email,
        f'Appointment Confirmation - {HOSPITAL_NAME}',
        html,
    )
    if not ok:
        _lambda_fallback(
            'BOOKING_CONFIRMATION',
            email=booking.patient.email,
            name=booking.patient.name,
            doctor_name=booking.doctor.name,
            date=str(slot.date),
            time=f"{slot.start_time.strftime('%H:%M')} - {slot.end_time.strftime('%H:%M')}",
        )
    return ok


def send_appointment_reminder(booking):
    """Send appointment reminder (24h before)."""
    slot = booking.slot
    html = render_to_string('emails/appointment_reminder.html', {
        'patient_name': booking.patient.name,
        'doctor_name': booking.doctor.name,
        'date': slot.date,
        'time': f"{slot.start_time.strftime('%H:%M')} - {slot.end_time.strftime('%H:%M')}",
        'hospital_name': HOSPITAL_NAME,
        'hospital_address': HOSPITAL_ADDRESS,
    })
    return _send_html_email(
        booking.patient.email,
        f'Reminder: Appointment Tomorrow - {HOSPITAL_NAME}',
        html,
    )

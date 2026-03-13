"""
AWS Lambda handler for sending emails.
Supports: SIGNUP_WELCOME, BOOKING_CONFIRMATION
Uses Gmail SMTP.
"""
import json
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def get_email_content(email_type: str, **kwargs) -> tuple:
    """Return (subject, body) for email type."""
    if email_type == 'SIGNUP_WELCOME':
        name = kwargs.get('name', 'User')
        return (
            'Welcome to Hospital Management System',
            f'Hi {name},\n\nWelcome to HMS! Your account has been created successfully.\n\nBest regards,\nHMS Team'
        )
    if email_type == 'BOOKING_CONFIRMATION':
        name = kwargs.get('name', 'User')
        doctor = kwargs.get('doctor_name', 'Doctor')
        date = kwargs.get('date', '')
        time = kwargs.get('time', '')
        return (
            'Appointment Confirmation - HMS',
            f'Hi {name},\n\nYour appointment has been confirmed.\n\n'
            f'Doctor: Dr. {doctor}\nDate: {date}\nTime: {time}\n\n'
            f'Best regards,\nHMS Team'
        )
    return ('HMS Notification', 'No content.')


def send_email_smtp(to_email: str, subject: str, body: str) -> bool:
    """Send email via Gmail SMTP. Returns True on success or in mock mode (no creds)."""
    gmail_user = os.environ.get('GMAIL_USER')
    gmail_pass = os.environ.get('GMAIL_PASSWORD')
    if not gmail_user or not gmail_pass:
        print('GMAIL_USER or GMAIL_PASSWORD not set - skipping send (mock mode)')
        return True  # Return True so Django doesn't treat as failure during local dev

    msg = MIMEMultipart()
    msg['From'] = gmail_user
    msg['To'] = to_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(gmail_user, gmail_pass)
            server.sendmail(gmail_user, to_email, msg.as_string())
        return True
    except Exception as e:
        print(f'SMTP error: {e}')
        return False


def send_email(event, context):
    """
    Lambda handler - expects event body with:
    { "type": "SIGNUP_WELCOME"|"BOOKING_CONFIRMATION", "email": "...", ... }
    """
    try:
        if isinstance(event.get('body'), str):
            body = json.loads(event.get('body', '{}'))
        else:
            body = event.get('body', event)

        email_type = body.get('type')
        to_email = body.get('email')
        if not email_type or not to_email:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'Missing type or email'})
            }

        subject, email_body = get_email_content(email_type, **body)
        ok = send_email_smtp(to_email, subject, email_body)

        return {
            'statusCode': 200 if ok else 500,
            'body': json.dumps({'sent': ok})
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

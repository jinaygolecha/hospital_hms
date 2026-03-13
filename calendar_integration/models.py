"""OAuth token storage for Google Calendar."""
from django.db import models
from django.conf import settings


class GoogleCalendarToken(models.Model):
    """Stores OAuth2 tokens for Google Calendar per user."""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='google_calendar_token',
    )
    access_token = models.TextField(blank=True)
    refresh_token = models.TextField(blank=True)
    token_expiry = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Google Calendar - {self.user.name}"

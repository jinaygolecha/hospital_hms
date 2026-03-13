"""Forms for doctors app."""
from django import forms
from bookings.models import AvailabilitySlot


class AvailabilitySlotForm(forms.ModelForm):
    """Form for creating/editing availability slots."""
    class Meta:
        model = AvailabilitySlot
        fields = ['date', 'start_time', 'end_time']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }

    def clean(self):
        from django.utils import timezone
        data = super().clean()
        start = data.get('start_time')
        end = data.get('end_time')
        date = data.get('date')
        if start and end and start >= end:
            raise forms.ValidationError('End time must be after start time.')
        if date and date < timezone.localdate():
            raise forms.ValidationError('Date must be in the future.')
        return data

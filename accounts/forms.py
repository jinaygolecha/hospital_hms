"""Forms for accounts app."""
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, DoctorProfile, PatientProfile


class SignUpForm(UserCreationForm):
    """Signup form with role selection."""
    name = forms.CharField(max_length=255, required=True)
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(
        choices=[(User.Role.DOCTOR, 'Doctor'), (User.Role.PATIENT, 'Patient')],
        required=True,
    )
    specialization = forms.CharField(max_length=255, required=False, label='Specialization (doctors only)')
    phone = forms.CharField(max_length=20, required=False, label='Phone (patients only)')

    class Meta:
        model = User
        fields = ('username', 'name', 'email', 'password1', 'password2', 'role')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].required = True

    def save(self, commit=True):
        user = super().save(commit=False)
        user.name = self.cleaned_data['name']
        user.email = self.cleaned_data['email']
        user.role = self.cleaned_data['role']
        if commit:
            user.save()
            if user.role == User.Role.DOCTOR:
                DoctorProfile.objects.get_or_create(user=user, defaults={
                    'specialization': self.cleaned_data.get('specialization', ''),
                })
            else:
                PatientProfile.objects.get_or_create(user=user, defaults={
                    'phone': self.cleaned_data.get('phone', ''),
                })
        return user

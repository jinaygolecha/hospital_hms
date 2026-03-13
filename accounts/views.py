"""Views for accounts app."""
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.views import LoginView
from django.utils.decorators import method_decorator
from django.views.generic import CreateView
from django.urls import reverse_lazy
from django.contrib import messages

from .forms import SignUpForm
from .models import User
from services.email_service import send_welcome

try:
    from django_ratelimit.decorators import ratelimit
    _RATELIMIT_AVAILABLE = True
except ImportError:
    _RATELIMIT_AVAILABLE = False
    ratelimit = lambda *a, **k: lambda f: f


@method_decorator(ratelimit(key='ip', rate='10/h', method='POST', block=False), name='post')
class SignUpView(CreateView):
    """Signup view with role selection."""
    form_class = SignUpForm
    template_name = 'accounts/signup.html'
    success_url = reverse_lazy('accounts:login')

    def post(self, request, *args, **kwargs):
        if _RATELIMIT_AVAILABLE and getattr(request, 'limited', False):
            messages.error(request, 'Too many signup attempts. Please try again later.')
            return self.get(request, *args, **kwargs)
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Account created successfully. Please log in.')
        try:
            send_welcome(self.object)
        except Exception as e:
            messages.warning(self.request, f'Welcome email could not be sent: {e}')
        return response


@method_decorator(ratelimit(key='ip', rate='5/15m', method='POST', block=False), name='post')
class LoginViewCustom(LoginView):
    """Custom login view with rate limiting."""
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

    def post(self, request, *args, **kwargs):
        if _RATELIMIT_AVAILABLE and getattr(request, 'limited', False):
            messages.error(request, 'Too many login attempts. Please try again in 15 minutes.')
            return self.get(request, *args, **kwargs)
        return super().post(request, *args, **kwargs)


def logout_view(request):
    """Logout view."""
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('accounts:landing')


def login_redirect(request):
    """Redirect user based on role after login."""
    if request.user.is_authenticated:
        if request.user.is_doctor:
            return redirect('doctors:dashboard')
        if request.user.is_patient:
            return redirect('bookings:patient_dashboard')
        if request.user.is_staff:
            return redirect('admin_dashboard')
    return redirect('accounts:landing')


def landing_page(request):
    """Landing page."""
    return render(request, 'landing.html')


def admin_dashboard(request):
    """Admin analytics dashboard - staff only."""
    from django.contrib.admin.views.decorators import staff_member_required
    from django.utils import timezone
    from django.db.models import Count
    from datetime import timedelta
    from bookings.models import Booking

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('accounts:login')
    today = timezone.localdate()
    appointments_per_day = []
    for i in range(14):
        d = today - timedelta(days=13 - i)
        c = Booking.objects.filter(slot__date=d, status=Booking.Status.CONFIRMED).count()
        appointments_per_day.append({'date': d, 'count': c})
    doctor_activity = User.objects.filter(role=User.Role.DOCTOR).annotate(
        booking_count=Count('doctor_bookings')
    ).order_by('-booking_count')[:10]
    total_doctors = User.objects.filter(role=User.Role.DOCTOR).count()
    total_patients = User.objects.filter(role=User.Role.PATIENT).count()
    total_bookings = Booking.objects.filter(status=Booking.Status.CONFIRMED).count()
    return render(request, 'admin_dashboard.html', {
        'appointments_per_day': appointments_per_day,
        'doctor_activity': doctor_activity,
        'total_doctors': total_doctors,
        'total_patients': total_patients,
        'total_bookings': total_bookings,
    })

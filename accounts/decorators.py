"""Role-based access decorators."""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def doctor_required(view_func):
    """Restrict view to doctors only."""
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if not request.user.is_doctor:
            messages.error(request, 'Access denied. Doctor role required.')
            return redirect('landing')
        return view_func(request, *args, **kwargs)
    return _wrapped


def patient_required(view_func):
    """Restrict view to patients only."""
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if not request.user.is_patient:
            messages.error(request, 'Access denied. Patient role required.')
            return redirect('landing')
        return view_func(request, *args, **kwargs)
    return _wrapped

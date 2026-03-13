"""Management command to create sample doctors, patients, and slots with Indian names."""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import time as dt_time

from accounts.models import User, DoctorProfile, PatientProfile
from bookings.models import AvailabilitySlot

DOCTOR_NAMES = [
    'Rahul Sharma', 'Priya Patel', 'Amit Verma', 'Neha Gupta', 'Vikram Singh',
    'Kavita Reddy', 'Sanjay Deshmukh', 'Pooja Nair', 'Rajesh Iyer', 'Divya Menon',
]
PATIENT_NAMES = [
    'Arjun Mehta', 'Ananya Desai', 'Rohan Kulkarni', 'Sneha Iyer', 'Aditya Joshi',
    'Kriti Kapoor', 'Vikram Pillai', 'Meera Krishnan', 'Rahul Bhatia', 'Pooja Chaturvedi',
]
PHONE_PREFIXES = ['98765', '87654', '76543', '90123', '81234']


def fake_phone(i):
    return f"{PHONE_PREFIXES[i % len(PHONE_PREFIXES)]}{i:05d}"


class Command(BaseCommand):
    help = 'Create 10 doctors, 10 patients, and 5 slots per doctor'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true', help='Recreate even if data exists')

    def handle(self, *args, **options):
        if not options.get('force') and User.objects.filter(role=User.Role.DOCTOR).exists():
            self.stdout.write('Sample data already exists. Use --force to recreate.')
            return

        specialties = [
            'Cardiology', 'Dermatology', 'Neurology', 'Pediatrics', 'Orthopedics',
            'General Medicine', 'Ophthalmology', 'Psychiatry', 'Radiology', 'Surgery'
        ]

        self.stdout.write('Creating sample data...')
        today = timezone.localdate()

        doctors = []
        for i in range(10):
            name = DOCTOR_NAMES[i]
            user, _ = User.objects.update_or_create(
                username=f'doctor{i+1}',
                defaults={
                    'email': f'doctor{i+1}@hms.test',
                    'name': name,
                    'role': User.Role.DOCTOR,
                }
            )
            user.set_password('testpass123')
            user.save()
            DoctorProfile.objects.get_or_create(user=user, defaults={
                'specialization': specialties[i % len(specialties)],
            })
            doctors.append(user)

        for i in range(10):
            name = PATIENT_NAMES[i]
            user, _ = User.objects.update_or_create(
                username=f'patient{i+1}',
                defaults={
                    'email': f'patient{i+1}@hms.test',
                    'name': name,
                    'role': User.Role.PATIENT,
                }
            )
            user.set_password('testpass123')
            user.save()
            PatientProfile.objects.get_or_create(user=user, defaults={'phone': fake_phone(i)})

        from datetime import timedelta
        for doctor in doctors:
            for j in range(5):
                slot_date = today + timedelta(days=j + 1)
                for k in range(5):
                    start_h = 9 + k
                    AvailabilitySlot.objects.get_or_create(
                        doctor=doctor,
                        date=slot_date,
                        start_time=dt_time(start_h, 0),
                        defaults={'end_time': dt_time(start_h, 30)},
                    )

        self.stdout.write(self.style.SUCCESS(
            f'Created 10 doctors, 10 patients, and 125 availability slots.'
        ))
        self.stdout.write('Test logins: doctor1..doctor10, patient1..patient10, password: testpass123')

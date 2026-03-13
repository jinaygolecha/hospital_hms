# Hospital Management System (HMS)

A production-ready Mini Hospital Management System with doctor availability, patient bookings, Google Calendar integration, and serverless email notifications.

## Tech Stack

- **Backend**: Django (Python)
- **Database**: PostgreSQL
- **Frontend**: Bootstrap 5, Django templates
- **Auth**: Django built-in (role-based: Doctor/Patient)
- **Email**: AWS Lambda + Serverless Framework (Gmail SMTP)
- **Calendar**: Google Calendar API

---

## Local Development Setup

### Prerequisites

- Python 3.10+
- PostgreSQL 14+
- Node.js 18+ (for Serverless)

### 1. Python & Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. PostgreSQL

```bash
# Create database
psql -U postgres -c "CREATE DATABASE hms_db;"

# Or using SQL
# CREATE DATABASE hms_db;
# CREATE USER hms_user WITH PASSWORD 'yourpassword';
# GRANT ALL PRIVILEGES ON DATABASE hms_db TO hms_user;
```

### 3. Environment Variables

```bash
cp .env.example .env
# Edit .env with your DB credentials
# For quick local testing without PostgreSQL: set USE_SQLITE=1
```

### 4. Django Setup

```bash
cd hospital_hms
python manage.py migrate
python manage.py createsuperuser   # Optional
python manage.py create_sample_data
python manage.py runserver
```

### 5. Serverless Email Service (Optional for local)

```bash
cd serverless_email_service
npm install
npx serverless offline
```

Runs at `http://localhost:3000`. Set `EMAIL_SERVICE_URL=http://localhost:3000/dev/send_email` in `.env`.

For Gmail SMTP: set `GMAIL_USER` and `GMAIL_PASSWORD` (App Password) in env before running serverless offline.

---

## Running Locally

### Terminal 1 - Django
```bash
cd hospital_hms
python manage.py runserver
```

### Terminal 2 - Serverless (optional)
```bash
cd hospital_hms/serverless_email_service
npx serverless offline
```

### Test Accounts (after create_sample_data)
- Doctors: `doctor1` ... `doctor10` / password: `testpass123`
- Patients: `patient1` ... `patient10` / password: `testpass123`

---

## Project Structure

```
hospital_hms/
├── manage.py
├── hms_project/          # Django settings
├── accounts/             # User, auth, signup, login
├── doctors/              # Doctor dashboard, availability slots
├── bookings/             # Patient booking, availability viewer
├── email_client/         # Lambda HTTP client for emails
├── calendar_integration/ # Google Calendar integration
├── templates/
├── serverless_email_service/
│   ├── handler.py
│   └── serverless.yml
└── requirements.txt
```

---

## Deployment Guide

### Django on Render / EC2

1. **Database**: Create PostgreSQL instance (Render, RDS, or managed Postgres).
2. **Environment**: Set all vars from `.env.example`.
3. **Build**:
   ```bash
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py collectstatic --noinput
   ```
4. **Run**: `gunicorn hms_project.wsgi:application`

### PostgreSQL

- Use managed Postgres (AWS RDS, Render, Supabase).
- Set `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_PORT`.

### AWS Lambda (Serverless Email)

```bash
cd serverless_email_service
npm install
npx serverless deploy
```

Set `GMAIL_USER` and `GMAIL_PASSWORD` in AWS Lambda environment or `serverless.yml` env.

Update Django `EMAIL_SERVICE_URL` to the deployed Lambda URL:
`https://xxxxx.execute-api.region.amazonaws.com/dev/send_email`

---

## Error Handling

- **Slot already booked**: Transaction + `select_for_update` prevents double booking.
- **Invalid login**: Django auth messages.
- **Calendar API failure**: Logged; user sees warning; booking still succeeds.
- **Email service failure**: Warning shown; booking still succeeds.

---

## License

MIT

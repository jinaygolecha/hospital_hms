# HMS - Quick Setup Instructions

## Step-by-Step Local Setup

### 1. Install Python 3.10+
Download from [python.org](https://python.org).

### 2. Install PostgreSQL (or use SQLite)
- **PostgreSQL**: Download from [postgresql.org](https://postgresql.org). Create database: `CREATE DATABASE hms_db;`
- **SQLite** (no install): Set `USE_SQLITE=1` in environment for quick testing.

### 3. Clone/Open Project
```bash
cd hospital_hms
```

### 4. Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate   # Linux/Mac
```

### 5. Install Dependencies
```bash
pip install -r requirements.txt
```

### 6. Configure Environment
```bash
copy .env.example .env   # Windows
# cp .env.example .env   # Linux/Mac
```
Edit `.env` - set `USE_SQLITE=1` for SQLite, or DB credentials for PostgreSQL.

### 7. Run Migrations
```bash
python manage.py migrate
```

### 8. Create Sample Data
```bash
python manage.py create_sample_data
```

### 9. Run Django
```bash
python manage.py runserver
```
Open http://127.0.0.1:8000

### 10. (Optional) Run Email Service
```bash
cd serverless_email_service
npm install
npx serverless offline
```
Set `GMAIL_USER` and `GMAIL_PASSWORD` for real emails, or leave unset for mock mode.

---

## Test Accounts
- Doctor: `doctor1` / `testpass123`
- Patient: `patient1` / `testpass123`

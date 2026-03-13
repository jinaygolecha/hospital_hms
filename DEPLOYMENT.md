# HMS Deployment Guide

## Prerequisites

- Python 3.10+
- PostgreSQL 14+
- Node.js 18+ (for Serverless)
- AWS Account (for Lambda deployment)

---

## 1. Django on AWS EC2

### Launch EC2 instance
- Amazon Linux 2 or Ubuntu 22.04
- t2.micro or larger
- Open ports: 22 (SSH), 80 (HTTP), 443 (HTTPS)

### Setup
```bash
sudo apt update
sudo apt install python3-pip python3-venv nginx postgresql-client -y
sudo apt install libpq-dev -y  # for psycopg2

# Clone/copy project
cd /home/ubuntu
# Upload your hospital_hms folder

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn

# Set environment
export DJANGO_SECRET_KEY=your-production-secret
export DEBUG=False
export ALLOWED_HOSTS=your-ec2-ip,yourdomain.com
export DB_HOST=your-rds-endpoint
export DB_NAME=hms_db
export DB_USER=hms
export DB_PASSWORD=secure-password
export EMAIL_SERVICE_URL=https://xxxxx.execute-api.region.amazonaws.com/dev/send_email

python manage.py migrate
python manage.py collectstatic --noinput
python manage.py create_sample_data  # Optional
```

### Gunicorn systemd service
`/etc/systemd/system/gunicorn.service`:
```ini
[Unit]
Description=Gunicorn HMS
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/hospital_hms
ExecStart=/home/ubuntu/venv/bin/gunicorn --workers 3 --bind unix:/tmp/gunicorn.sock hms_project.wsgi:application
Restart=always
Environment="PATH=/home/ubuntu/venv/bin"
EnvironmentFile=/home/ubuntu/.env

[Install]
WantedBy=multi-user.target
```

### Nginx
```nginx
server {
    listen 80;
    server_name your-domain.com;
    location /static/ {
        alias /home/ubuntu/hospital_hms/staticfiles/;
    }
    location / {
        proxy_pass http://unix:/tmp/gunicorn.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 2. Django on Render

1. New Web Service → Connect repo
2. Build: `pip install -r requirements.txt`
3. Start: `gunicorn hms_project.wsgi:application`
4. Add environment variables (DB_*, DJANGO_SECRET_KEY, etc.)
5. Add PostgreSQL from Render Dashboard
6. Auto-link DB or set DATABASE_URL

---

## 3. PostgreSQL

### AWS RDS
- Create PostgreSQL instance
- Security group: allow 5432 from EC2/app
- Note endpoint, set DB_HOST

### Render
- Create PostgreSQL from dashboard
- Internal URL provided automatically

---

## 4. AWS Lambda (Serverless Email)

```bash
cd serverless_email_service
npm install
npx serverless deploy
```

Set Lambda env vars in AWS Console or serverless.yml:
- GMAIL_USER
- GMAIL_PASSWORD (use Gmail App Password)

Deployed URL: `https://<api-id>.execute-api.<region>.amazonaws.com/dev/send_email`

Update Django `EMAIL_SERVICE_URL` to this URL.

---

## 5. Google Calendar (Optional)

1. Create project in Google Cloud Console
2. Enable Google Calendar API
3. Create OAuth 2.0 credentials
4. Store tokens per user (requires extra model/flow)
5. Set `GOOGLE_CALENDAR_ENABLED=True`

For MVP, calendar can remain disabled; booking works without it.

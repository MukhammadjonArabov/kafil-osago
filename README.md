# 🚗 KAFIL-SUG'URTA OSAGO PLATFORMASI

KAFIL-SUG'URTA kompaniyasining OSAGO sug'urta mahsuloti uchun ishlab chiqilgan production-ready backend platforma.

Platforma tashqi sug'urta API'lari, payment tizimlari va referral engine bilan integratsiya qilingan.

---

# 📌 Texnologiyalar

## Backend

* Python 3.12+
* Django 5+
* Django REST Framework

## Database & Cache

* PostgreSQL
* Redis

## Async Tasks

* Celery

## Authentication

* JWT Authentication (SimpleJWT)
* SMS OTP Verification

## Admin Panel

* Django Jazzmin

## Documentation

* drf-spectacular (Swagger/OpenAPI)

## PDF Generation

* WeasyPrint
* QRCode

## Utilities

* Requests
* Pillow
* python-dotenv

---

# 🚀 Asosiy Funksiyalar

## 🔐 Auth & User System

* SMS OTP authentication
* JWT access/refresh tokens
* Spam protection
* Custom User model
* Referral system

## 🚘 OSAGO Sug'urta Tizimi

* KAFIL API integratsiyasi
* Sug'urta narxini hisoblash
* Polis yaratish
* Polis status tracking
* PDF polis generation
* QR code support

## 💳 Payment System

* Click integration
* Payme integration
* Uzum integration
* Callback handling
* Idempotency protection
* Duplicate payment protection

## 👥 Referral System

* Referral links
* Cookie tracking
* Bonus calculation
* Referral statistics

## 🛠 Admin Panel

* Jazzmin dashboard
* Advanced filtering
* Search system
* CSV export
* Bulk actions
* Statistics dashboard

---

# 📦 O'rnatish

## 1. Repository clone qilish

```bash
git clone https://github.com/USERNAME/kafil-osago.git

cd kafil-osago
```

---

## 2. Virtual Environment yaratish

### Windows

```bash
python -m venv venv

venv\Scripts\activate
```

### Linux / Mac

```bash
python3 -m venv venv

source venv/bin/activate
```

---

## 3. Dependencies o'rnatish

```bash
pip install -r requirements.txt
```

---

# ⚙️ Environment Variables

`.env` fayl yarating:

```env
DEBUG=True

SECRET_KEY=your-secret-key

ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=kafil_osago
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

REDIS_HOST=127.0.0.1
REDIS_PORT=6379

KAFIL_API_URL=https://api.kafil.uz
KAFIL_API_TOKEN=your-token

CLICK_SECRET_KEY=your-click-key
PAYME_SECRET_KEY=your-payme-key
```

---

# 🐘 PostgreSQL Setup

## Database yaratish

```bash
createdb kafil_osago
```

---

# 🔴 Redis Setup

## Linux

```bash
sudo apt install redis-server
```

## MacOS

```bash
brew install redis
```

## Redis run

```bash
redis-server
```

---

# 🗃 Migration

```bash
python manage.py makemigrations

python manage.py migrate
```

---

# 👤 Superuser yaratish

```bash
python manage.py createsuperuser
```

---

# ▶️ Projectni ishga tushirish

## Django Runserver

```bash
python manage.py runserver
```

Project URL:

```text
http://127.0.0.1:8000/
```

---

# ⚡ Celery Worker

```bash
celery -A config worker -l info
```

---

# ⏰ Celery Beat

```bash
celery -A config beat -l info
```

---

# 📚 API Documentation

## Swagger

```text
http://127.0.0.1:8000/api/swagger/
```

## ReDoc

```text
http://127.0.0.1:8000/api/redoc/
```

---

# 🛡 Admin Panel

```text
http://127.0.0.1:8000/admin/
```

---

# 📡 API Endpoints

# 🔐 Authentication

```http
POST /api/v1/auth/send-otp/

POST /api/v1/auth/verify-otp/

POST /api/v1/auth/refresh/
```

---

# 👤 Users

```http
GET /api/v1/users/profile/

PATCH /api/v1/users/update-profile/
```

---

# 🚘 OSAGO Policies

```http
GET /api/v1/policies/

POST /api/v1/policies/

GET /api/v1/policies/{id}/

POST /api/v1/policies/calculate/

POST /api/v1/policies/{id}/confirm-payment/

GET /api/v1/policies/{id}/download-pdf/
```

---

# 💳 Payments

```http
GET /api/v1/payments/

GET /api/v1/payments/{id}/

POST /api/v1/payments/check-status/

POST /api/v1/payments/callback/
```

---

# 👥 Referrals

```http
GET /api/v1/referrals/

GET /api/v1/referrals/stats/

GET /api/v1/referrals/link/
```

---

# 🗂 Project Structure

```text
kafil-osago/
│
├── apps/
│   ├── users/
│   ├── osago/
│   ├── payments/
│   ├── referrals/
│   └── common/
│
├── config/
│
├── media/
│
├── logs/
│
├── requirements.txt
│
├── manage.py
│
└── README.md
```

---

# 🔒 Security

* JWT Authentication
* Rate Limiting
* Secure Headers
* Request Validation
* CORS Protection
* SQL Injection Protection
* CSRF Protection

---

# 📄 PDF Generation

Tizim avtomatik ravishda:

* QR code
* Polis raqami
* Sug'urta muddati
* Avtomobil ma'lumotlari

bilan PDF polis yaratadi.

---

# 📊 Database Models

## User

* full_name
* phone
* referral_code
* referred_by

## Policy

* policy_number
* gov_number
* premium
* status
* pdf_file

## Payment

* provider
* amount
* status
* transaction_id

## Referral

* referrer
* referred_user
* bonus_amount

## OTP

* phone
* code
* expires_at

---

# 🧪 Testing

## All tests

```bash
pytest
```

## Coverage

```bash
pytest --cov=apps
```

---

# 📈 Performance

* Redis caching
* Celery async tasks
* Database indexes
* Optimized queries
* Pagination

---

# 📝 Logging

Logs saqlanadi:

```text
logs/debug.log
```

---

# 🔗 Foydali Linklar

* Django Documentation
* Django REST Framework
* Celery Documentation
* PostgreSQL Documentation
* Redis Documentation

---

# 📄 License

MIT License

---

# 👨‍💻 Developer

Backend Developer:
Mukhammadjon Arabov

---

# 🚀 Status

✅ Production Ready

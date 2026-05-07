# KAFIL-SUG'URTA OSAGO PLATFORMASI

KAFIL-SUG'URTA kompaniyasining OSAGO sug'urta mahsuloti uchun tashqi API bilan integratsiya qilingan production-ready backend platforma.

## 📋 Texnologiyalar

- **Python 3.12+**
- **Django 5+**
- **Django REST Framework**
- **PostgreSQL**
- **Redis**
- **Celery**
- **JWT Authentication (SimpleJWT)**
- **Jazzmin Admin Panel**
- **drf-spectacular** (Swagger/OpenAPI)
- **WeasyPrint** (PDF generation)
- **Requests** (HTTP client)
- **python-dotenv** (Environment variables)
- **Pillow** (Image processing)
- **QRCode** (QR generation)

## 🚀 Xususiyatlar

### Auth & User System
- ✅ SMS OTP orqali authentication
- ✅ JWT tokens (access/refresh)
- ✅ Spam protection (1 SMS/minut)
- ✅ Custom user model
- ✅ Referral system

### OSAGO Policy Management
- ✅ KAFIL API bilan integratsiya
- ✅ Premium hisoblash
- ✅ Policy creation va tracking
- ✅ PDF generation QR code bilan
- ✅ Policy status synchronization

### Payment System
- ✅ Click, Payme, Uzum uchun universal architecture
- ✅ Callback handling
- ✅ Idempotency
- ✅ Duplicate payment protection
- ✅ Transaction atomicity

### Referral System
- ✅ Referral link tracking
- ✅ Cookie-based tracking
- ✅ Bonus calculation
- ✅ Statistics

### Admin Panel
- ✅ Jazzmin professional dashboard
- ✅ Advanced filtering va search
- ✅ CSV export
- ✅ Custom actions
- ✅ Bulk operations

## 📦 O'rnatish

### 1. Virtual Environment yaratish

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 2. Dependencies o'rnatish

```bash
pip install -r requirements.txt
```

### 3. Environment variables

```bash
cp .env.example .env
# .env faylini o'z sozlamalaringiz bilan to'ldiring
```

### 4. Database setup

```bash
# PostgreSQL xizmati ishga tushirilgan bo'lishi kerak
# Migration jarayonini boshlash
python manage.py migrate
```

### 5. Static files

```bash
python manage.py collectstatic --noinput
```

### 6. Superuser yaratish

```bash
python manage.py createsuperuser
```

## 🔧 Konfiguratsiya

### PostgreSQL

```bash
# Linux/Mac
createdb kafil_osago
createuser kafil_user
psql kafil_osago

# SQL da:
ALTER USER kafil_user WITH PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE kafil_osago TO kafil_user;
```

### Redis

```bash
# Linux
sudo apt-get install redis-server
redis-server

# Mac
brew install redis
redis-server

# Windows
# Redis for Windows o'rnatish yoki WSL foydalanish
```

## 🏃 Development

### Django runserver

```bash
python manage.py runserver
# http://localhost:8000 da mavjud
```

### Celery worker

```bash
celery -A config worker -l info
```

### Celery beat (scheduled tasks)

```bash
celery -A config beat -l info
```

### Swagger Documentation

```
http://localhost:8000/api/swagger/
http://localhost:8000/api/redoc/
```

### Admin Panel

```
http://localhost:8000/admin/
```

## 📚 API Endpoints

### Authentication
```
POST /api/v1/auth/send_otp/
POST /api/v1/auth/verify_otp/
POST /api/v1/auth/refresh/
```

### User
```
GET /api/v1/users/
GET /api/v1/users/profile/
PATCH /api/v1/users/update_profile/
```

### OSAGO Policies
```
GET /api/v1/policies/
POST /api/v1/policies/
GET /api/v1/policies/{id}/
POST /api/v1/policies/calculate_premium/
POST /api/v1/policies/{id}/confirm_payment/
POST /api/v1/policies/{id}/download_pdf/
```

### Payments
```
GET /api/v1/payments/
GET /api/v1/payments/{id}/
POST /api/v1/payments/check_status/
POST /api/v1/payments/click_callback/
```

### Referrals
```
GET /api/v1/referrals/
GET /api/v1/referrals/stats/
GET /api/v1/referrals/link/
```

## 🗂️ Project Structure

```
kafil-osago/
├── config/                 # Django configuration
│   ├── settings.py        # Settings
│   ├── urls.py            # URL routing
│   ├── wsgi.py            # WSGI
│   ├── celery.py          # Celery configuration
│   └── __init__.py
├── apps/
│   ├── users/             # User authentication
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   ├── services.py
│   │   ├── urls.py
│   │   └── admin.py
│   ├── osago/             # OSAGO policies
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   ├── tasks.py
│   │   ├── urls.py
│   │   ├── admin.py
│   │   └── services/
│   │       ├── kafil.py   # KAFIL API integration
│   │       ├── policy.py  # Policy service
│   │       └── business.py
│   ├── payments/          # Payment processing
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   ├── urls.py
│   │   └── admin.py
│   ├── referrals/         # Referral system
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   ├── urls.py
│   │   └── admin.py
│   └── common/            # Shared utilities
│       └── models.py
├── media/                 # Generated PDFs, images
├── logs/                  # Application logs
├── manage.py
├── requirements.txt
├── .env.example
└── README.md
```

## 🔐 Security

- ✅ JWT authentication
- ✅ Rate limiting (spam protection)
- ✅ CORS configuration
- ✅ Secure headers
- ✅ Request validation
- ✅ Environment variables for secrets
- ✅ SQL injection prevention (ORM)
- ✅ CSRF protection

## 📊 Database Models

### User
- phone (unique)
- full_name
- is_phone_verified
- referral_code
- referred_by (foreign key)

### Policy
- user
- policy_number
- gov_number
- tech_passport
- premium
- start_date, end_date
- status
- pdf_file
- raw_response

### Payment
- policy
- provider
- transaction_id
- amount
- status
- paid_at

### Referral
- referrer
- referred_user
- bonus_amount
- status
- completed_at

### OTP
- phone
- code
- expires_at
- attempts
- is_verified

## 🚨 Error Handling

Barcha errors professional JSON format'da qaytariladi:

```json
{
  "detail": "Error message",
  "code": "error_code"
}
```

## 📝 Logging

Logs `logs/debug.log` ga saqlanadi:

```
INFO 2024-05-07 12:00:00 Policy created successfully
ERROR 2024-05-07 12:05:00 KAFIL API request failed
```

## 🧪 Testing

```bash
# Barcha tests
pytest

# Bitta test file
pytest tests/test_auth.py

# Coverage
pytest --cov=apps
```

## 🐛 Debugging

Django Debug Toolbar o'rnatish (development uchun):

```bash
pip install django-debug-toolbar
```

## 📈 Performance

- Database indexing qo'shilgan
- Caching (Redis) configured
- Async tasks (Celery) integrated
- Pagination default 20 items

## 🔄 CI/CD

GitHub Actions bilan deployment setup:

```yaml
name: Deploy
on: [push]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Run tests
        run: pytest
```

## 📞 Support

Muammolar yoki savollar uchun:
- Email: support@kafil.uz
- Phone: +998 (XX) XXX-XX-XX

## 📄 License

MIT License - Copyright (c) 2024 KAFIL-SUG'URTA

## 🙏 Contribution

Ushbu projectga contributlar qabul qilinadi!

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📚 Foydali linklar

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Celery Documentation](https://docs.celeryproject.io/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [JWT Authentication](https://django-rest-framework-simplejwt.readthedocs.io/)

---

**Version**: 1.0.0  
**Last Updated**: May 7, 2024  
**Status**: Production Ready ✅

#   k a f i l - o s a g o  
 
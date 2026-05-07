# Tez Boshlang'ich Qo'llanma (Quick Start Guide)

## 5 Minutda Loyiha Boshlang'ich

### 1️⃣ Repository Klonlash va Virtual Environment

```bash
# Linux/Mac
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 2️⃣ Paketlar O'rnatish

```bash
pip install -r requirements.txt
```

### 3️⃣ Environment Sozlamash

```bash
cp .env.example .env
# .env faylini quyidagi qiymatlar bilan to'ldiring:
# DEBUG=True
# SECRET_KEY=your-secret-key
# DATABASE_URL=postgres://user:password@localhost:5432/kafil_osago
# KAFIL_API_TOKEN=your-token
```

### 4️⃣ Database Setup

```bash
# PostgreSQL yaratish
createdb kafil_osago

# Migratsiyalarni ishga tushirish
python manage.py migrate

# Superuser yaratish
python manage.py createsuperuser

# Loyiha ma'lumotlarini tayyorlash
python manage.py init_project
```

### 5️⃣ Redis Ishga Tushirish

```bash
# Linux/Mac
redis-server

# Windows: Redis for Windows o'rnatish yoki WSL
```

### 6️⃣ Django Serverini Boshlash

```bash
python manage.py runserver
```

Endi http://localhost:8000 da mavjud:
- **Admin Panel**: http://localhost:8000/admin/
- **API Swagger**: http://localhost:8000/api/swagger/
- **API ReDoc**: http://localhost:8000/api/redoc/

### 7️⃣ Celery Ishga Tushirish (alohida terminal)

```bash
# Celery worker
celery -A config worker -l info

# Celery beat (alohida terminal)
celery -A config beat -l info
```

## 🧪 Test Qilish

```bash
# Barcha testlar
pytest

# Bitta test file
pytest tests/conftest.py -v

# Coverage hisoboti
pytest --cov=apps
```

## 📚 API Endpoints Tezkor Ro'yxati

| Method | Endpoint | Tavsifi |
|--------|----------|---------|
| POST | `/api/v1/auth/send_otp/` | OTP yuborish |
| POST | `/api/v1/auth/verify_otp/` | OTP tasdiqlash |
| GET | `/api/v1/users/profile/` | Profil ko'rish |
| POST | `/api/v1/policies/` | Polisa yaratish |
| POST | `/api/v1/policies/calculate_premium/` | Premiumni hisoblash |
| GET | `/api/v1/payments/` | To'lovlarni ko'rish |
| GET | `/api/v1/referrals/link/` | Referral linkini olish |

## 🐛 Debugging

### Django Shell

```bash
python manage.py shell
```

### Django Debug Toolbar

```bash
# o'rnatish
pip install django-debug-toolbar

# settings.py ga qo'shish
INSTALLED_APPS += ['debug_toolbar']
MIDDLEWARE += ['debug_toolbar.middleware.DebugToolbarMiddleware']
```

### Logs Ko'rish

```bash
tail -f logs/debug.log
```

## 🔑 Admin Panel Kirish

1. http://localhost:8000/admin/ ga o'tish
2. Yaratgan superuser login va parolini kiritish
3. Policies, Users, Payments bilan ishlash

## 📝 Foydalanuvchi Yaratish

```bash
python manage.py shell
```

```python
from apps.users.models import User
user = User.objects.create_user(
    phone='+998901234567',
    full_name='Test User'
)
user.is_phone_verified = True
user.save()
```

## 🔄 Migratsiyalar

```bash
# Yangi migratsiya yaratish
python manage.py makemigrations

# Migratsiyalarni ko'rish
python manage.py showmigrations

# Migratsiyalarni ishga tushirish
python manage.py migrate

# Bitta app uchun
python manage.py migrate osago
```

## 📦 Staticlar va Media

```bash
# Staticlarni to'plash
python manage.py collectstatic --noinput

# Media fayllar saqlanadi: /media/
# PDF fayllar: /media/policies/pdfs/
```

## 🚀 Production Deployment

```bash
# Gunicorn ishga tushirish
gunicorn config.wsgi:application --bind 0.0.0.0:8000

# Nginx bilan proxy
# Nginx konf-da qo'shish:
# location / {
#     proxy_pass http://127.0.0.1:8000;
# }
```

## 🆘 Muammo Yechish

### OTP yuborilmayapti?
```python
# SMS service integratsiya qo'shish kerak
# tasks.py dagi send_sms_task() ni to'ldirish
```

### Database xatosi?
```bash
# PostgreSQL ishga tushgani tekshirish
psql kafil_osago

# Migrations qayta ishga tushirish
python manage.py migrate --fake-initial
```

### Redis bilan muammo?
```bash
# Redis status tekshirish
redis-cli ping
# Javob: PONG

# Redis restart
redis-cli shutdown
redis-server
```

### Celery ishlamayapti?
```bash
# Celery worker log'ni ko'rish
celery -A config worker -l debug

# Task queue'ni tozalash
celery -A config purge
```

## 🔍 API Testing cURL bilan

```bash
# OTP yuborish
curl -X POST http://localhost:8000/api/v1/auth/send_otp/ \
  -H "Content-Type: application/json" \
  -d '{"phone": "+998901234567"}'

# Polisa yaratish (token kerak)
curl -X POST http://localhost:8000/api/v1/policies/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "gov_number": "01A123BC",
    "tech_passport": "AA1234567",
    "start_date": "2024-05-07",
    "end_date": "2025-05-07"
  }'
```

## 📊 Database Backup

```bash
# Backup yaratish
pg_dump kafil_osago > backup.sql

# Restore qilish
psql kafil_osago < backup.sql
```

## 🔐 Security Checklist

- [ ] `.env` faylida SECRET_KEY o'zgartirildi
- [ ] DEBUG = False (production da)
- [ ] ALLOWED_HOSTS to'g'ri konfiguratsiya qilingan
- [ ] Database parolini o'zgartirildi
- [ ] Redis parolini o'zgartirildi
- [ ] CORS sozlamalari to'g'ri
- [ ] SSL/HTTPS ishga tushirildi
- [ ] KAFIL API token xavfli saqlanildi

## 📞 Foydali Komandalar

```bash
# Project strukturani ko'rish
tree -I 'venv|__pycache__|*.pyc'

# Barcha installed paketlarni ko'rish
pip list

# Requirements o'zlashtirish
pip freeze > requirements.txt

# Code style tekshirish
black --check apps/
flake8 apps/

# Code formatlash
black apps/
isort apps/

# Project size
du -sh .

# Git status
git status
```

## ✅ Common Tasks

### Foydalanuvchini admin qilish

```bash
python manage.py shell
```

```python
from apps.users.models import User
user = User.objects.get(phone='+998901234567')
user.is_staff = True
user.is_superuser = True
user.save()
```

### Polisani qayta hisoblash

```bash
python manage.py shell
```

```python
from apps.osago.services.kafil import KafilService
from apps.osago.models import Policy

kafil = KafilService()
policy = Policy.objects.first()
result, error = kafil.calculate_policy({
    'gov_number': policy.gov_number,
    'tech_passport': policy.tech_passport,
    'start_date': str(policy.start_date),
    'end_date': str(policy.end_date),
})
```

### Celery task'ni manual ishga tushirish

```bash
python manage.py shell
```

```python
from apps.osago.tasks import cleanup_expired_otps_task
cleanup_expired_otps_task.delay()
```

## 📚 Qo'shimcha Resurslar

- [Django Docs](https://docs.djangoproject.com/)
- [DRF Docs](https://www.django-rest-framework.org/)
- [Celery Docs](https://docs.celeryproject.io/)
- [PostgreSQL Docs](https://www.postgresql.org/docs/)
- [Swagger/OpenAPI](https://swagger.io/)

## 🎓 Learning Path

1. Django va DRF asoslarni o'rganish
2. Models va Serializers'ni tushunish
3. Views va ViewSets'ni o'rganish
4. API endpoints'ni test qilish (Swagger)
5. Admin panel'da modellar bilan ishlash
6. Celery async task'larni tushunish
7. JWT authentication'ni tushunish
8. Production deployment'ga tayyorlash

## 🎉 Tayyor!

Endi siz KAFIL-OSAGO platformasi bilan ishlashga tayyor. Happier coding! 🚀

---

**Version**: 1.0.0  
**Last Updated**: May 7, 2024

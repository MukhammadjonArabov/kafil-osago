@echo off
REM Setup script for KAFIL-OSAGO project on Windows

echo 🚀 KAFIL-OSAGO Project Setup
echo ============================

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

REM Install dependencies
echo 📥 Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM Create .env file if not exists
if not exist .env (
    echo 📝 Creating .env file from template...
    copy .env.example .env
    echo ⚠️  Please update .env file with your configuration
)

REM Create logs directory
echo 📁 Creating logs directory...
if not exist logs mkdir logs

REM Run migrations
echo 🔄 Running migrations...
python manage.py migrate

REM Initialize project data
echo 🌱 Initializing project data...
python manage.py init_project

REM Collect static files
echo 📦 Collecting static files...
python manage.py collectstatic --noinput

echo.
echo ✅ Setup complete!
echo.
echo Next steps:
echo 1. Update .env file with your configuration
echo 2. Start Redis: redis-server
echo 3. Start Django: python manage.py runserver
echo 4. Start Celery: celery -A config worker -l info
echo 5. Start Celery Beat: celery -A config beat -l info
echo.
echo 📚 Access Admin Panel: http://localhost:8000/admin/
echo 📚 Access API Docs: http://localhost:8000/api/swagger/

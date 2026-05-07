#!/bin/bash
# Setup script for KAFIL-OSAGO project

echo "🚀 KAFIL-OSAGO Project Setup"
echo "============================"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if not exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please update .env file with your configuration"
fi

# Create logs directory
echo "📁 Creating logs directory..."
mkdir -p logs

# Run migrations
echo "🔄 Running migrations..."
python manage.py migrate

# Create superuser
echo "👤 Creating superuser..."
python manage.py createsuperuser --noinput --username admin || true

# Initialize project data
echo "🌱 Initializing project data..."
python manage.py init_project

# Collect static files
echo "📦 Collecting static files..."
python manage.py collectstatic --noinput

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Update .env file with your configuration"
echo "2. Start Redis: redis-server"
echo "3. Start Django: python manage.py runserver"
echo "4. Start Celery: celery -A config worker -l info"
echo "5. Start Celery Beat: celery -A config beat -l info"
echo ""
echo "📚 Access Admin Panel: http://localhost:8000/admin/"
echo "📚 Access API Docs: http://localhost:8000/api/swagger/"

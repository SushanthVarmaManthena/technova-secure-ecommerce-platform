#!/bin/bash

# backend/run.sh - Start Django backend
# Usage: cd backend && ./run.sh (or from root: ./backend/run.sh)
# Server: http://localhost:8000
# Stop: Ctrl+C

set -e

echo "🐍 Starting Backend (Django via Daphne on http://localhost:8000)..."

# Optional: Install dependencies (uncomment if needed)
# pip install -r requirements.txt

# Optional: Create database (uncomment if needed)
# python manage.py makemigrations

# Apply migrations (if needed)
# python manage.py migrate

# python manage.py runserver 0.0.0.0:8000
python3 clear_cache.py

python -m daphne -b 0.0.0.0 -p 8000 config.asgi:application

# celery -A config worker -l info  --concurrency=4
echo "Backend stopped."

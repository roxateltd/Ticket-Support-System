#!/bin/bash

# Production startup script for HR Support Ticket System
# This script handles the production deployment process

set -e

echo "Starting HR Support Ticket System deployment..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "Error: .env file not found. Please create it from .env.production template."
    exit 1
fi

# Load environment variables
set -a
source .env
set +a

# Wait for database to be ready
echo "Waiting for database to be ready..."
for i in {1..30}; do
    if pg_isready -h "$DATABASE_HOST" -p "$DATABASE_PORT" -U "$DATABASE_USER" 2>/dev/null; then
        echo "Database is ready!"
        break
    fi
    echo "Waiting for database... ($i/30)"
    sleep 2
done

# Run database migrations
echo "Running database migrations..."
alembic upgrade head

# Create necessary directories
mkdir -p logs
mkdir -p backups

# Set proper permissions
chmod 755 .
chmod 644 *.py
chmod 644 *.txt
chmod 644 *.md

# Start the application with Gunicorn
echo "Starting application with Gunicorn..."
exec gunicorn app.main:app \
    --bind 0.0.0.0:8000 \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --access-logfile logs/access.log \
    --error-logfile logs/error.log \
    --log-level info \
    --timeout 30 \
    --keep-alive 10 \
    --max-requests 1000 \
    --max-requests-jitter 50
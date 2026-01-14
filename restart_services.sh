#!/bin/bash

# Ticket Support System - Service Restart Script
# This script restarts the Docker containers for the Ticket Support System

set -e

echo "================================================"
echo "Ticket Support System - Service Restart"
echo "================================================"
echo ""

# Change to the correct directory
cd "/home/sami/Desktop/Ticket Support/HR-Support-System/Ticket-Support-System"

echo "📁 Working directory: $(pwd)"
echo ""

# Check Docker availability
echo "🐳 Checking Docker..."
if ! docker ps >/dev/null 2>&1; then
    echo "❌ ERROR: Cannot access Docker daemon"
    echo ""
    echo "To fix this, run the following command (requires sudo):"
    echo "  sudo usermod -aG docker \$USER"
    echo "  newgrp docker"
    echo ""
    exit 1
fi

echo "✅ Docker is available"
echo ""

# Stop existing containers
echo "🛑 Stopping existing containers..."
docker-compose down 2>/dev/null || true

# Start services
echo "🚀 Starting services with docker-compose..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check service health
echo ""
echo "📊 Service Status:"
echo "================================================"

# Check PostgreSQL
echo -n "PostgreSQL: "
if docker exec ticket_postgres pg_isready -U husain -d ticket >/dev/null 2>&1; then
    echo "✅ Running"
else
    echo "⚠️  Starting..."
fi

# Check App
echo -n "FastAPI App: "
if docker ps | grep -q "ticket_app"; then
    echo "✅ Running"
else
    echo "❌ Failed to start"
fi

# Check Nginx
echo -n "Nginx: "
if docker ps | grep -q "ticket_nginx"; then
    echo "✅ Running"
else
    echo "❌ Failed to start"
fi

echo "================================================"
echo ""
echo "🎉 Services started!"
echo ""
echo "📍 Access the application at:"
echo "   - Local:  http://localhost/  (or http://localhost:8000/)"
echo "   - Domain: https://tickets.aqlaan.com/"
echo ""
echo "📚 API Documentation:"
echo "   - http://localhost:8000/docs"
echo ""
echo "View logs:"
echo "   docker-compose logs -f"
echo ""

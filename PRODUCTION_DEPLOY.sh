#!/bin/bash

# ============================================================================
# QUICK DEPLOYMENT COMMANDS FOR PRODUCTION
# ============================================================================
# Run these commands on the production server at: 82.29.180.179
# Domain: aqlaan.com
#
# Copy and paste each command block to set up the Ticket Support System
# ============================================================================

echo "================================================"
echo "TICKET SUPPORT SYSTEM - PRODUCTION DEPLOYMENT"
echo "================================================"
echo ""
echo "Server: aqlaan.com (82.29.180.179)"
echo "Domain: tickets.aqlaan.com"
echo ""
echo "This script provides the commands needed."
echo "Copy/paste each section into your production server."
echo ""

echo ""
echo "============================================"
echo "STEP 1: PREPARE DIRECTORY"
echo "============================================"
cat << 'EOF'
# Create application directory
sudo mkdir -p /opt/ticket-support-system
cd /opt/ticket-support-system

# Copy project files (from your local machine):
# scp -r ~/Desktop/Ticket\ Support/HR-Support-System/Ticket-Support-System/* \
#     root@aqlaan.com:/opt/ticket-support-system/

# Or clone from GitHub (if available):
# git clone <repository-url> /opt/ticket-support-system
EOF

echo ""
echo "============================================"
echo "STEP 2: SETUP USING DOCKER (RECOMMENDED)"
echo "============================================"
cat << 'EOF'
cd /opt/ticket-support-system

# Pull the Docker image
docker pull ghcr.io/husainf4l/tickiting-system:latest

# Create .env file
cat > .env << 'ENVEOF'
DB_USER=husain
DB_PASSWORD=TT%%oo77
DB_NAME=ticket
DB_PORT=5432
APP_PORT=8000
JWT_SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DEBUG=False
ENVEOF

# Stop existing containers (if any)
docker-compose down 2>/dev/null || true

# Start services
docker-compose up -d

# Wait for services to be ready
sleep 10

# Verify services are running
docker ps
docker-compose logs app | tail -20

# Test the API
curl http://localhost:8000/docs

EOF

echo ""
echo "============================================"
echo "STEP 3: SETUP NATIVE (WITHOUT DOCKER)"
echo "============================================"
cat << 'EOF'
cd /opt/ticket-support-system

# Setup Python virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file
cat > .env << 'ENVEOF'
DATABASE_URL=sqlite:///./tickets.db
JWT_SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DEBUG=False
ENVEOF

# Test run locally
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# In another terminal, test:
curl http://localhost:8000/docs

EOF

echo ""
echo "============================================"
echo "STEP 4: CONFIGURE NGINX"
echo "============================================"
cat << 'EOF'
# Create Nginx configuration
sudo tee /etc/nginx/sites-available/tickets.aqlaan.com << 'NGINXEOF'
upstream ticket_app {
    server localhost:8000;
}

# HTTP to HTTPS redirect
server {
    listen 80;
    listen [::]:80;
    server_name tickets.aqlaan.com;

    location / {
        return 301 https://$server_name$request_uri;
    }

    # Allow Let's Encrypt certificate verification
    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }
}

# HTTPS Server (Main)
server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name tickets.aqlaan.com;

    # SSL Certificate Paths
    ssl_certificate /etc/letsencrypt/live/tickets.aqlaan.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/tickets.aqlaan.com/privkey.pem;

    # SSL/TLS Configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;

    # Security Headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Logging
    access_log /var/log/nginx/tickets-access.log;
    error_log /var/log/nginx/tickets-error.log;

    # Proxy to FastAPI Application
    location / {
        proxy_pass http://ticket_app;
        
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";

        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}
NGINXEOF

# Enable the site
sudo ln -sf /etc/nginx/sites-available/tickets.aqlaan.com /etc/nginx/sites-enabled/

# Test Nginx configuration
sudo nginx -t

# Reload Nginx
sudo systemctl reload nginx

# Verify Nginx is running
sudo systemctl status nginx

EOF

echo ""
echo "============================================"
echo "STEP 5: SETUP SYSTEMD SERVICE (for auto-start)"
echo "============================================"
cat << 'EOF'
# Create systemd service file
sudo tee /etc/systemd/system/ticket-support.service << 'SERVICEEOF'
[Unit]
Description=Ticket Support System FastAPI
After=network.target postgresql.service

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/opt/ticket-support-system
Environment="PATH=/opt/ticket-support-system/venv/bin"
ExecStart=/opt/ticket-support-system/venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --access-log
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
SERVICEEOF

# Enable and start the service
sudo systemctl daemon-reload
sudo systemctl enable ticket-support
sudo systemctl start ticket-support

# Check status
sudo systemctl status ticket-support

# View logs
sudo journalctl -u ticket-support -f

EOF

echo ""
echo "============================================"
echo "STEP 6: VERIFY DEPLOYMENT"
echo "============================================"
cat << 'EOF'
# Check if app is running
curl http://localhost:8000/docs

# Check Nginx is proxying correctly
curl -I http://tickets.aqlaan.com/  # Should redirect to HTTPS

# Check HTTPS (if SSL is configured)
curl -I https://tickets.aqlaan.com/  # Should return 200 OK

# Monitor logs in real-time
# For Docker:
docker-compose logs -f app

# For Native + Systemd:
sudo journalctl -u ticket-support -f

# For Nginx:
sudo tail -f /var/log/nginx/tickets-access.log

EOF

echo ""
echo "============================================"
echo "STEP 7: TROUBLESHOOTING"
echo "============================================"
cat << 'EOF'
# If you get 502 Bad Gateway:

# 1. Check if app is running
curl http://localhost:8000/docs

# 2. Check Nginx error log
sudo tail -f /var/log/nginx/tickets-error.log

# 3. Check app logs (if using Docker)
docker-compose logs app

# 4. Check app logs (if using systemd)
sudo journalctl -u ticket-support -20

# 5. Verify app is listening on port 8000
sudo netstat -tlnp | grep 8000
# or
sudo ss -tlnp | grep 8000

# 6. Restart services
# Docker:
docker-compose restart

# Systemd:
sudo systemctl restart ticket-support

# Nginx:
sudo systemctl restart nginx

EOF

echo ""
echo "================================================"
echo "✅ DEPLOYMENT COMPLETE!"
echo "================================================"
echo ""
echo "After running the above steps:"
echo "1. Access https://tickets.aqlaan.com"
echo "2. View API docs at https://tickets.aqlaan.com/docs"
echo "3. Monitor logs as shown in Step 7"
echo ""
echo "For questions, check: FIX_SUMMARY.md"
echo ""

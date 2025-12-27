#!/bin/bash

# ============================================================================
# Ticket Support System - Nginx Setup & Configuration
# ============================================================================
# This script configures Nginx to proxy to the FastAPI application
# for the domain: tickets.aqlaan.com

echo "================================================"
echo "Nginx Configuration Setup for Ticket Support System"
echo "================================================"
echo ""

NGINX_CONF="/etc/nginx/sites-available/tickets.aqlaan.com"
NGINX_ENABLED="/etc/nginx/sites-enabled/tickets.aqlaan.com"
SOURCE_CONF="/home/sami/Desktop/Ticket Support/tickets.conf"

echo "⚠️  NOTE: The following commands require root/sudo access."
echo ""
echo "Copy and paste these commands to configure Nginx:"
echo ""
echo "============================================"
echo ""

# Create the nginx configuration
cat << 'NGINX_EOF'
# Step 1: Create/update the Nginx site configuration
cat > /etc/nginx/sites-available/tickets.aqlaan.com << 'EOF'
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
        
        # Standard headers
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;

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
EOF

# Step 2: Enable the site
ln -sf /etc/nginx/sites-available/tickets.aqlaan.com /etc/nginx/sites-enabled/

# Step 3: Test Nginx configuration
nginx -t

# Step 4: Reload Nginx
systemctl reload nginx

echo "✅ Nginx configured successfully!"
echo ""
echo "Access the application at: https://tickets.aqlaan.com"
NGINX_EOF

echo ""
echo "============================================"
echo ""
echo "Alternatively, if you need HTTP-only (no SSL):"
echo ""
echo "============================================"
echo ""

# Create HTTP-only configuration
cat << 'HTTP_ONLY'
cat > /etc/nginx/sites-available/tickets.aqlaan.com << 'EOF'
upstream ticket_app {
    server localhost:8000;
}

server {
    listen 80;
    listen [::]:80;
    server_name tickets.aqlaan.com;

    # Logging
    access_log /var/log/nginx/tickets-access.log;
    error_log /var/log/nginx/tickets-error.log;

    # Proxy to FastAPI Application
    location / {
        proxy_pass http://ticket_app;
        
        # Standard headers
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}
EOF

# Enable and test
ln -sf /etc/nginx/sites-available/tickets.aqlaan.com /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx

echo "✅ Nginx configured for HTTP!"
echo "Access the application at: http://tickets.aqlaan.com"
HTTP_ONLY

echo ""
echo "============================================"
echo ""
echo "To manually setup:"
echo "1. Copy the tickets.conf to Nginx:"
echo "   sudo cp \"$SOURCE_CONF\" \"$NGINX_CONF\""
echo ""
echo "2. Enable the site:"
echo "   sudo ln -sf \"$NGINX_CONF\" \"$NGINX_ENABLED\""
echo ""
echo "3. Test configuration:"
echo "   sudo nginx -t"
echo ""
echo "4. Reload Nginx:"
echo "   sudo systemctl reload nginx"
echo ""
echo "================================================"
echo ""

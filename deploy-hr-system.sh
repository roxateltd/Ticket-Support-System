#!/bin/bash

# HR Support System Deployment Script
# Run this on the server: bash deploy-hr-system.sh

set -e

echo "======================================"
echo "HR Support System Deployment"
echo "======================================"
echo ""

# Configuration
APP_DIR="/opt/hr-support-system"
IMAGE="ghcr.io/husainf4l/hr-support-system:latest"
DB_PASSWORD="TT%%oo77"
DB_PORT=5433
APP_PORT=8001
DOMAIN="hr-support.aqlaan.com"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}Step 1: Create application directory${NC}"
mkdir -p $APP_DIR
cd $APP_DIR
echo -e "${GREEN}✓ Directory created: $APP_DIR${NC}\n"

echo -e "${BLUE}Step 2: Pull Docker image${NC}"
docker pull $IMAGE
echo -e "${GREEN}✓ Image pulled successfully${NC}\n"

echo -e "${BLUE}Step 3: Stop existing containers (if any)${NC}"
docker stop hr_app hr_db 2>/dev/null || true
docker rm hr_app hr_db 2>/dev/null || true
echo -e "${GREEN}✓ Old containers removed${NC}\n"

echo -e "${BLUE}Step 4: Start PostgreSQL database${NC}"
docker run -d \
  --name hr_db \
  --restart unless-stopped \
  -e POSTGRES_DB=hrtickets \
  -e POSTGRES_USER=husain \
  -e POSTGRES_PASSWORD="$DB_PASSWORD" \
  -p $DB_PORT:5432 \
  -v hr_postgres_data:/var/lib/postgresql/data \
  postgres:15-alpine
echo -e "${GREEN}✓ Database container started on port $DB_PORT${NC}\n"

echo -e "${BLUE}Step 5: Wait for database to be ready${NC}"
sleep 10
for i in {1..30}; do
  if docker exec hr_db pg_isready -U husain -d hrtickets 2>/dev/null; then
    echo -e "${GREEN}✓ Database is ready${NC}\n"
    break
  fi
  if [ $i -eq 30 ]; then
    echo -e "${YELLOW}Warning: Database may not be ready, continuing anyway${NC}\n"
  fi
  sleep 2
done

echo -e "${BLUE}Step 6: Start HR API application${NC}"
docker run -d \
  --name hr_app \
  --restart unless-stopped \
  -e DATABASE_HOST=hr_db \
  -e DATABASE_PORT=5432 \
  -e DATABASE_NAME=hrtickets \
  -e DATABASE_USER=husain \
  -e DATABASE_PASSWORD="$DB_PASSWORD" \
  -e CORS_ORIGINS="https://aqlaan.com,https://$DOMAIN" \
  -e ALLOWED_HOSTS="aqlaan.com,$DOMAIN,localhost,127.0.0.1" \
  -e FORCE_HTTPS=True \
  -e DEBUG=False \
  -e LOG_LEVEL=INFO \
  -p $APP_PORT:8000 \
  --link hr_db:db \
  $IMAGE
echo -e "${GREEN}✓ Application container started on port $APP_PORT${NC}\n"

echo -e "${BLUE}Step 7: Wait for application to be healthy${NC}"
sleep 10
for i in {1..30}; do
  if curl -s http://localhost:$APP_PORT/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Application is healthy${NC}\n"
    break
  fi
  if [ $i -eq 30 ]; then
    echo -e "${YELLOW}Warning: Application may not be ready, check logs with: docker logs hr_app${NC}\n"
  fi
  sleep 2
done

echo -e "${BLUE}Step 8: Configure Nginx reverse proxy${NC}"

# Create Nginx configuration
mkdir -p /etc/nginx/sites-available

cat > /etc/nginx/sites-available/hr-support.conf << 'EOF'
# HR Support System - HTTP to HTTPS redirect
server {
    listen 80;
    server_name hr-support.aqlaan.com;
    
    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }
    
    location / {
        return 301 https://$server_name$request_uri;
    }
}

# HR Support System - HTTPS
server {
    listen 443 ssl http2;
    server_name hr-support.aqlaan.com;
    
    # SSL will be configured after certbot setup
    # ssl_certificate /etc/letsencrypt/live/hr-support.aqlaan.com/fullchain.pem;
    # ssl_certificate_key /etc/letsencrypt/live/hr-support.aqlaan.com/privkey.pem;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    client_max_body_size 100M;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    
    location / {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
    
    location /api/ {
        proxy_pass http://127.0.0.1:8001/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
EOF

# Enable site
ln -sf /etc/nginx/sites-available/hr-support.conf /etc/nginx/sites-enabled/hr-support.conf

# Test Nginx config
nginx -t > /dev/null 2>&1 && echo -e "${GREEN}✓ Nginx configuration valid${NC}\n" || {
  echo -e "${YELLOW}⚠ Nginx configuration has errors, skipping reload${NC}\n"
  exit 1
}

# Reload Nginx
systemctl reload nginx || systemctl restart nginx
echo -e "${GREEN}✓ Nginx configured and reloaded${NC}\n"

echo -e "${BLUE}Step 9: Set up SSL certificate with Let's Encrypt${NC}"

if [ ! -d "/etc/letsencrypt/live/$DOMAIN" ]; then
  echo "Installing certbot..."
  apt-get update > /dev/null 2>&1 && apt-get install -y certbot python3-certbot-nginx > /dev/null 2>&1 || true
  
  echo ""
  echo "Running certbot for $DOMAIN..."
  echo "(This may prompt you for email and to agree to terms)"
  certbot certonly --nginx -d $DOMAIN --non-interactive --agree-tos --email admin@aqlaan.com --no-eff-email 2>&1 | grep -E "Certificate|ALREADY_EXISTS|successfully" || true
else
  echo -e "${GREEN}✓ Certificate already exists${NC}\n"
fi

# Update Nginx config with SSL paths if certificate exists
if [ -f "/etc/letsencrypt/live/$DOMAIN/fullchain.pem" ]; then
  sed -i 's|# ssl_certificate /etc/letsencrypt|ssl_certificate /etc/letsencrypt|g' /etc/nginx/sites-available/hr-support.conf
  nginx -t > /dev/null 2>&1 && systemctl reload nginx
  echo -e "${GREEN}✓ SSL certificate configured${NC}\n"
fi

echo ""
echo -e "${GREEN}======================================"
echo "✓ Deployment Complete!"
echo "=====================================${NC}"
echo ""
echo "HR Support System is running!"
echo ""
echo -e "${BLUE}Useful Commands:${NC}"
echo "  View logs:           docker logs -f hr_app"
echo "  Check database:      docker exec hr_db psql -U husain -d hrtickets -c 'SELECT 1'"
echo "  Restart app:         docker restart hr_app"
echo "  Stop services:       docker stop hr_app hr_db"
echo "  Start services:      docker start hr_app hr_db"
echo ""
echo -e "${BLUE}Access URLs:${NC}"
echo "  HTTP:                http://$DOMAIN (redirects to HTTPS)"
echo "  HTTPS:               https://$DOMAIN"
echo "  API:                 https://$DOMAIN/api/"
echo "  Health check:        curl http://127.0.0.1:$APP_PORT/health"
echo ""
echo -e "${BLUE}Database Info:${NC}"
echo "  Host:                localhost"
echo "  Port:                $DB_PORT"
echo "  Database:            hrtickets"
echo "  User:                husain"
echo ""

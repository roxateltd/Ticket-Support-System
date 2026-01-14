# HR Support System - Server Deployment Guide

## Image Ready
✅ Docker image: `ghcr.io/husainf4l/hr-support-system:latest` (pushed to GHCR)

## Server Deployment Steps

### 1. SSH to Server
```bash
ssh root@82.29.180.179
```

### 2. Create HR System Directory
```bash
mkdir -p /opt/hr-support-system
cd /opt/hr-support-system
```

### 3. Pull Docker Image
```bash
docker pull ghcr.io/husainf4l/hr-support-system:latest
```

### 4. Deploy with Docker Compose
Copy the production docker-compose file to server and deploy:

```bash
# Create docker-compose.yml with settings for port 8001
docker-compose -f docker-compose.production.yml up -d
```

Or run individually:
```bash
# Start database
docker run -d \
  --name hr_db \
  -e POSTGRES_DB=hrtickets \
  -e POSTGRES_USER=husain \
  -e POSTGRES_PASSWORD=TT%%oo77 \
  -p 5433:5432 \
  -v postgres_data:/var/lib/postgresql/data \
  postgres:15-alpine

# Start HR application
docker run -d \
  --name hr_app \
  -e DATABASE_HOST=hr_db \
  -e DATABASE_PORT=5432 \
  -e DATABASE_NAME=hrtickets \
  -e DATABASE_USER=husain \
  -e DATABASE_PASSWORD=TT%%oo77 \
  -e CORS_ORIGINS="https://aqlaan.com,https://hr-support.aqlaan.com" \
  -e ALLOWED_HOSTS="aqlaan.com,hr-support.aqlaan.com,localhost,127.0.0.1" \
  -e FORCE_HTTPS=True \
  -p 8001:8000 \
  --link hr_db:db \
  ghcr.io/husainf4l/hr-support-system:latest
```

### 5. Verify Running
```bash
# Check containers
docker ps -a | grep hr_

# Test API
curl http://localhost:8001/health
curl http://localhost:8001/api/v1/health
```

### 6. Nginx Configuration
Add this to `/etc/nginx/sites-available/hr-support.conf`:

```nginx
server {
    listen 80;
    server_name hr-support.aqlaan.com;
    
    location / {
        return 301 https://$server_name$request_uri;
    }
}

server {
    listen 443 ssl http2;
    server_name hr-support.aqlaan.com;
    
    ssl_certificate /etc/letsencrypt/live/hr-support.aqlaan.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/hr-support.aqlaan.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    
    client_max_body_size 100M;
    
    location / {
        proxy_pass http://localhost:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }
    
    # API endpoints
    location /api/ {
        proxy_pass http://localhost:8001/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable the site:
```bash
ln -s /etc/nginx/sites-available/hr-support.conf /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx
```

### 7. Set up SSL Certificate
```bash
certbot certonly --standalone -d hr-support.aqlaan.com
# Follow prompts
```

### 8. Test Access
```bash
# From server
curl https://hr-support.aqlaan.com/health

# From local machine
curl https://hr-support.aqlaan.com/health
```

## Configuration Notes

- **HR App Port**: 8001 (to avoid conflict with Ticket System on 9001)
- **Database Port**: 5433 (local PostgreSQL on 5432)
- **Database**: hrtickets (separate from ticket system)
- **Credentials**: husain:TT%%oo77
- **CORS**: Configured for both aqlaan.com and hr-support.aqlaan.com
- **HTTPS**: Enabled and required

## Backup Database

```bash
# Backup HR database
docker exec hr_db pg_dump -U husain hrtickets > hr_backup_$(date +%Y%m%d_%H%M%S).sql

# Restore if needed
cat backup_file.sql | docker exec -i hr_db psql -U husain hrtickets
```

## Monitoring

```bash
# View logs
docker logs -f hr_app

# Check health
curl http://localhost:8001/health

# Database status
docker exec hr_db psql -U husain -d hrtickets -c "SELECT version();"
```

## Cleanup (if needed)

```bash
# Stop containers
docker-compose -f docker-compose.production.yml down

# Remove containers
docker rm hr_app hr_db

# Remove image
docker rmi ghcr.io/husainf4l/hr-support-system:latest
```

# HR Support System - Quick Deployment Guide

## Automated Deployment (Recommended)

Copy the script to your server and run it:

```bash
# On your local machine
scp deploy-hr-system.sh root@aqlaan.com:/opt/
ssh root@aqlaan.com "bash /opt/deploy-hr-system.sh"
```

Or if you have direct server access:
```bash
bash deploy-hr-system.sh
```

## Manual Deployment (Step-by-step)

If you prefer to run commands manually:

### 1. Pull the Docker image
```bash
docker pull ghcr.io/husainf4l/hr-support-system:latest
```

### 2. Stop existing containers
```bash
docker stop hr_app hr_db 2>/dev/null || true
docker rm hr_app hr_db 2>/dev/null || true
```

### 3. Start PostgreSQL database
```bash
docker run -d \
  --name hr_db \
  --restart unless-stopped \
  -e POSTGRES_DB=hrtickets \
  -e POSTGRES_USER=husain \
  -e POSTGRES_PASSWORD=TT%%oo77 \
  -p 5433:5432 \
  -v hr_postgres_data:/var/lib/postgresql/data \
  postgres:15-alpine
```

### 4. Wait for database
```bash
sleep 10
docker exec hr_db pg_isready -U husain -d hrtickets
```

### 5. Start HR application
```bash
docker run -d \
  --name hr_app \
  --restart unless-stopped \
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

### 6. Verify application is running
```bash
sleep 5
curl http://localhost:8001/health
```

### 7. Configure Nginx
Create `/etc/nginx/sites-available/hr-support.conf`:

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
    ssl_prefer_server_ciphers on;
    
    client_max_body_size 100M;
    
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    
    location / {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable and test:
```bash
ln -sf /etc/nginx/sites-available/hr-support.conf /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx
```

### 8. Set up SSL certificate
```bash
apt-get update && apt-get install -y certbot python3-certbot-nginx
certbot certonly --nginx -d hr-support.aqlaan.com \
  --non-interactive --agree-tos --email admin@aqlaan.com
```

Then reload Nginx:
```bash
systemctl reload nginx
```

## Verification

### Check containers are running
```bash
docker ps -a | grep hr_
```

### Test API endpoints
```bash
# Health check
curl http://localhost:8001/health

# From browser or curl
curl https://hr-support.aqlaan.com/health
```

### View application logs
```bash
docker logs -f hr_app
```

### Check database
```bash
docker exec hr_db psql -U husain -d hrtickets -c "SELECT version();"
```

## Troubleshooting

### Application won't start
```bash
docker logs hr_app
```

### Database connection error
```bash
docker exec hr_db psql -U husain -d hrtickets -c "SELECT 1"
```

### Nginx not working
```bash
nginx -t  # Test config
systemctl status nginx
```

### SSL certificate issues
```bash
certbot certificates
certbot renew --dry-run
```

## Database Backup

```bash
# Backup
docker exec hr_db pg_dump -U husain hrtickets > hr_backup_$(date +%Y%m%d_%H%M%S).sql

# Restore
cat hr_backup_DATE.sql | docker exec -i hr_db psql -U husain hrtickets
```

## System Information

- **Application Port**: 8001 (HTTP)
- **Database Port**: 5433 (external), 5432 (internal)
- **Domain**: hr-support.aqlaan.com
- **Database**: hrtickets
- **User**: husain
- **Image**: ghcr.io/husainf4l/hr-support-system:latest

---

**Status**: HR-Support-System image is ready to deploy ✅
**Image**: Pushed to GHCR ✅
**Deployment**: Ready for manual or automated execution

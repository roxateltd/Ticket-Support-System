# 🚀 NGINX Setup for https://tickets.aqlaan.com/

## Current Status
- ✅ Docker image deployed to production
- ✅ FastAPI backend running on port 8000
- ✅ PostgreSQL database connected
- ✅ All code changes deployed
- ⏳ **PENDING**: Nginx reverse proxy & SSL setup

## What You Need To Do

### Step 1: SSH to Your Server
```bash
ssh husain@aqlaan.com
```

### Step 2: Run This Command
Copy and paste the **entire block** below into your terminal after you're logged in:

```bash
sudo bash << 'EOF'
# Create certbot directory
mkdir -p /var/www/certbot

# Create Nginx configuration
cat > /etc/nginx/sites-available/tickets.conf << 'NGINX'
upstream ticket_app { server localhost:8000; }

server {
    listen 80; listen [::]:80;
    server_name tickets.aqlaan.com;
    location / { return 301 https://$server_name$request_uri; }
    location /.well-known/acme-challenge/ { root /var/www/certbot; }
}

server {
    listen 443 ssl http2; listen [::]:443 ssl http2;
    server_name tickets.aqlaan.com;
    ssl_certificate /etc/letsencrypt/live/tickets.aqlaan.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/tickets.aqlaan.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_prefer_server_ciphers on;
    add_header Strict-Transport-Security "max-age=31536000" always;
    
    location / {
        proxy_pass http://ticket_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
NGINX

# Enable the config
ln -sf /etc/nginx/sites-available/tickets.conf /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# Test Nginx
nginx -t

# Reload Nginx
systemctl reload nginx

# Get SSL certificate
certbot certonly --webroot -w /var/www/certbot -d tickets.aqlaan.com --agree-tos -n -m husain@aqlaan.com

# Final reload
systemctl reload nginx

# Enable auto-renewal
systemctl enable certbot.timer
systemctl start certbot.timer

echo "✅ Setup Complete!"
EOF
```

### Step 3: Verify It Works
After the command completes successfully, visit:
```
https://tickets.aqlaan.com/
```

You should see all your tickets! 🎉

## What This Does
1. Creates Nginx reverse proxy configuration
2. Redirects HTTP → HTTPS
3. Obtains SSL certificate from Let's Encrypt
4. Sets up auto-renewal for the certificate
5. Proxies requests to FastAPI on localhost:8000

## Troubleshooting
If certbot fails, try:
```bash
sudo certbot certonly --webroot -w /var/www/certbot -d tickets.aqlaan.com --agree-tos -m husain@aqlaan.com
```

Then reload Nginx:
```bash
sudo systemctl reload nginx
```

Visit https://tickets.aqlaan.com/ when done!

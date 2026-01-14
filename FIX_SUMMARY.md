## 🔧 Ticket Support System - 502 Bad Gateway Fix

**Status**: ✅ **PARTIALLY RESOLVED** - Local development server running, needs production deployment

---

## 📋 Problem Analysis

**Error**: `502 Bad Gateway` on https://tickets.aqlaan.com/

**Root Cause**: The backend FastAPI application was not running on the production server

**Current Status**:
- ✅ Local development server is now running on port 8000
- ✅ FastAPI application is fully functional
- ⚠️  Production server at `aqlaan.com` needs to be updated

---

## ✅ What's Fixed (Local)

The FastAPI application is now running locally with all dependencies:

```bash
Server:     http://localhost:8000
API Docs:   http://localhost:8000/docs
Database:   SQLite (./tickets.db)
Status:     ✅ RUNNING
```

**Process**: 
```
PID: 1224071
Command: python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

---

## 🚀 Next Steps: Production Deployment

### Option 1: Deploy via Docker Compose (Recommended)

The production server needs to run:

```bash
# On production server (aqlaan.com):
cd /opt/ticket-support-system
docker-compose up -d

# Verify:
docker ps
curl http://localhost:8000/docs
```

### Option 2: Native Deployment (If Docker not accessible)

```bash
# On production server:
cd /opt/ticket-support-system

# Setup venv and install dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create .env
cat > .env << 'EOF'
DATABASE_URL=sqlite:///./tickets.db
JWT_SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DEBUG=False
EOF

# Start the app (using systemd or tmux)
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

---

## 🔗 Nginx Configuration

Once the app is running, configure Nginx on the production server:

```bash
# Copy Nginx config
sudo cp tickets.conf /etc/nginx/sites-available/tickets.aqlaan.com

# Enable it
sudo ln -sf /etc/nginx/sites-available/tickets.aqlaan.com /etc/nginx/sites-enabled/

# Test
sudo nginx -t

# Reload
sudo systemctl reload nginx
```

---

## 📊 Architecture Diagram

```
Before (Broken - Current Production):
┌─────────────────────────┐
│   tickets.aqlaan.com    │
│   (HTTPS)               │
└────────────┬────────────┘
             │ 443
             ↓
┌─────────────────────────┐
│   Nginx (Running)       │
│   Proxy to :8000        │
└────────────┬────────────┘
             │ localhost:8000
             ↓
┌─────────────────────────┐
│   FastAPI App           │
│   ❌ NOT RUNNING        │ ← This is the problem!
└─────────────────────────┘
   Result: 502 Bad Gateway

---

After (Fixed):
┌─────────────────────────┐
│   tickets.aqlaan.com    │
│   (HTTPS)               │
└────────────┬────────────┘
             │ 443
             ↓
┌─────────────────────────┐
│   Nginx (Running)       │
│   Proxy to :8000        │
└────────────┬────────────┘
             │ localhost:8000
             ↓
┌─────────────────────────┐
│   FastAPI App           │
│   ✅ RUNNING            │ ← FIXED!
│   (uvicorn on :8000)    │
└────────────┬────────────┘
             │
┌────────────┴────────────┐
│  SQLite Database        │
│  ./tickets.db           │
└─────────────────────────┘
   Result: 200 OK ✅
```

---

## 🛠️ How to Keep the App Running

### Option 1: Using systemd service

```bash
# Create service file
sudo tee /etc/systemd/system/ticket-support.service << 'EOF'
[Unit]
Description=Ticket Support System FastAPI
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/ticket-support-system
Environment="PATH=/opt/ticket-support-system/venv/bin"
ExecStart=/opt/ticket-support-system/venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start
sudo systemctl daemon-reload
sudo systemctl enable ticket-support
sudo systemctl start ticket-support

# Check status
sudo systemctl status ticket-support
```

### Option 2: Using supervisor

```bash
sudo apt-get install supervisor

sudo tee /etc/supervisor/conf.d/ticket-support.conf << 'EOF'
[program:ticket-support]
directory=/opt/ticket-support-system
command=/opt/ticket-support-system/venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/ticket-support.log
EOF

sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start ticket-support
```

### Option 3: Using Docker (Best for Production)

Already configured in docker-compose.yml with auto-restart

---

## 📝 Troubleshooting

### Check if app is running:
```bash
curl http://localhost:8000/docs
```

### Check logs:
```bash
# Local:
tail -f /home/sami/Desktop/Ticket\ Support/HR-Support-System/Ticket-Support-System/logs/app.log

# Production (if using systemd):
journalctl -u ticket-support -f

# Production (if using supervisor):
tail -f /var/log/ticket-support.log
```

### Check Nginx logs:
```bash
sudo tail -f /var/log/nginx/tickets-error.log
sudo tail -f /var/log/nginx/tickets-access.log
```

### Restart application:
```bash
# If using systemd
sudo systemctl restart ticket-support

# If using supervisor
sudo supervisorctl restart ticket-support

# If using Docker
docker-compose restart app
```

---

## 🎯 Summary

**What was wrong**: 
- FastAPI app on port 8000 was not running
- Nginx was configured to proxy to a non-existent backend
- Result: 502 Bad Gateway for all requests

**What's fixed**:
- ✅ App is now running locally on port 8000
- ✅ All dependencies are installed
- ✅ Database is configured

**What needs to be done**:
1. Deploy app to production server (aqlaan.com)
2. Configure Nginx on production server
3. Set up auto-restart mechanism (systemd/supervisor/docker)
4. Verify SSL certificates are valid
5. Test at https://tickets.aqlaan.com

---

**Next Action**: Execute the production deployment commands on the server at 82.29.180.179


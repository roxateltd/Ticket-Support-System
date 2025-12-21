# Docker Setup - Complete Installation Guide

## 📦 What's Been Created

Your Ticket Support System now has complete Docker containerization with the following files:

### Core Docker Files:
1. **Dockerfile** - Builds the FastAPI application container
2. **docker-compose.yml** - Orchestrates all services (app, PostgreSQL, Nginx)
3. **.dockerignore** - Excludes unnecessary files from Docker build
4. **nginx.conf** - Nginx reverse proxy configuration
5. **.env.docker** - Environment variables for Docker deployment

### Helper Scripts:
- **docker-start.sh** - Bash script for Linux/macOS (auto-executable)
- **docker-start.bat** - Batch script for Windows
- **DOCKER_GUIDE.md** - Complete Docker documentation

---

## 🐳 Installing Docker

### Linux (Ubuntu/Debian)
```bash
# Install Docker
sudo apt-get update
sudo apt-get install -y docker.io docker-compose

# Add your user to docker group (optional - to avoid sudo)
sudo usermod -aG docker $USER
newgrp docker

# Verify installation
docker --version
docker-compose --version
```

### macOS
```bash
# Install Docker Desktop
# Download from: https://www.docker.com/products/docker-desktop

# Or use Homebrew:
brew install docker docker-compose

# Start Docker Desktop
open /Applications/Docker.app

# Verify installation
docker --version
docker-compose --version
```

### Windows 10/11
```
1. Download Docker Desktop from: https://www.docker.com/products/docker-desktop
2. Run installer and follow prompts
3. Restart computer when prompted
4. Launch Docker Desktop
5. Open PowerShell or CMD and verify:
   docker --version
   docker-compose --version
```

---

## 🚀 Quick Start

### Linux/macOS
```bash
# Navigate to project
cd /path/to/Ticket-Support-System

# Make script executable
chmod +x docker-start.sh

# Start everything
./docker-start.sh start

# View logs
./docker-start.sh logs

# Stop services
./docker-start.sh stop
```

### Windows
```cmd
# Navigate to project
cd C:\path\to\Ticket-Support-System

# Start everything
docker-start.bat start

# View logs
docker-start.bat logs

# Stop services
docker-start.bat stop
```

### Manual Docker Compose Commands (All Platforms)
```bash
# Build and start all services
docker-compose up -d

# View status
docker-compose ps

# View logs
docker-compose logs -f

# Stop services
docker-compose stop

# Remove everything
docker-compose down -v
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Docker Network                       │
│            (ticket_network - Bridge Network)            │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────────┐  ┌──────────────────┐            │
│  │   Nginx (80)     │  │  App (8000)      │            │
│  │  Reverse Proxy   │  │  FastAPI Server  │            │
│  │  Port: 80/443    │  │  Python 3.13     │            │
│  └────────┬─────────┘  └────────┬─────────┘            │
│           │                     │                       │
│           │ http                │ postgresql://          │
│           │                     │ postgres:5432         │
│  ┌────────▼─────────────────────▼─────────┐            │
│  │      PostgreSQL (5432)                  │            │
│  │      Database Server                    │            │
│  │      - users table                      │            │
│  │      - tickets table                    │            │
│  │      Volume: postgres_data              │            │
│  └─────────────────────────────────────────┘            │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 📊 Service Details

### 1. PostgreSQL Database
- **Image:** `postgres:17-alpine`
- **Container Name:** `ticket_postgres`
- **Port:** 5432 (internal) → 5432 (host)
- **Volume:** `postgres_data:/var/lib/postgresql/data`
- **Environment Variables:**
  - `POSTGRES_USER`: husain
  - `POSTGRES_PASSWORD`: TT%%oo77
  - `POSTGRES_DB`: ticket
- **Health Check:** Automatic

### 2. FastAPI Application
- **Image:** Built from `Dockerfile`
- **Container Name:** `ticket_app`
- **Port:** 8000 (internal) → 8000 (host)
- **Base Image:** `python:3.13-slim`
- **Dependencies:** All from requirements.txt + argon2-cffi
- **Volumes:**
  - `./app` → `/app/app`
  - `./templates` → `/app/templates`
  - `./static` → `/app/static`
  - `./logs` → `/app/logs`
- **Auto-reload:** Enabled for development

### 3. Nginx Reverse Proxy
- **Image:** `nginx:alpine`
- **Container Name:** `ticket_nginx`
- **Port:** 80 (internal) → 80 (host)
- **Config:** `./nginx.conf`
- **Features:**
  - Load balancing
  - Static file caching
  - Gzip compression
  - Rate limiting
  - Security headers
  - SSL/TLS ready

---

## ⚙️ Configuration

### Database Credentials
Edit `.env.docker`:
```bash
DB_USER=husain
DB_PASSWORD=TT%%oo77
DB_NAME=ticket
DB_PORT=5432
```

### Application Settings
```bash
APP_PORT=8000
DEBUG=False
JWT_SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### Using Different Database
```bash
# For remote database, modify docker-compose.yml:
# Change DATABASE_URL in app service environment:
DATABASE_URL: postgresql://user:pass@remote-host:5432/dbname
```

---

## 📝 Initialization

### First Time Setup
```bash
# 1. Start services
docker-compose up -d

# 2. Wait for services to be healthy
sleep 10

# 3. Create admin user
docker-compose exec app python seed_admin.py

# 4. Access application
# Web: http://localhost:8000
# API Docs: http://localhost:8000/docs
# Nginx: http://localhost
```

### Login Credentials
- **Username:** admin
- **Password:** admin123

---

## 🔍 Monitoring & Troubleshooting

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f app
docker-compose logs -f postgres
docker-compose logs -f nginx
```

### Check Service Status
```bash
# List running containers
docker-compose ps

# Check container details
docker inspect ticket_app
```

### Test Connections
```bash
# Test FastAPI
curl http://localhost:8000/docs

# Test Nginx
curl http://localhost

# Test PostgreSQL
docker-compose exec postgres psql -U husain -d ticket
```

### Execute Commands
```bash
# Run shell in app container
docker-compose exec app bash

# Run Python script
docker-compose exec app python seed_admin.py

# Access database
docker-compose exec postgres psql -U husain -d ticket -c "SELECT * FROM users;"
```

---

## 💾 Backup & Restore

### Backup Database
```bash
# Create backup
docker-compose exec -T postgres pg_dump -U husain -d ticket > backup.sql

# Or with timestamp
docker-compose exec -T postgres pg_dump -U husain -d ticket > backup_$(date +%Y%m%d_%H%M%S).sql
```

### Restore Database
```bash
# Restore from backup
docker-compose exec -T postgres psql -U husain -d ticket < backup.sql
```

### Backup Application Files
```bash
# Create archive of app directory
tar -czf ticket_app_backup.tar.gz app/ templates/ static/

# Restore from archive
tar -xzf ticket_app_backup.tar.gz
```

---

## 🔐 Security for Production

### 1. Change Default Credentials
```bash
# Edit .env.docker
DB_USER=production_user
DB_PASSWORD=GenerateStrongPassword123!
JWT_SECRET_KEY=VeryLongRandomSecretKeyForProduction
```

### 2. Enable HTTPS/SSL
```bash
# Create ssl directory
mkdir -p ssl

# Copy certificates
cp /path/to/cert.pem ssl/
cp /path/to/key.pem ssl/

# Edit nginx.conf and uncomment SSL section
```

### 3. Disable Debug Mode
```bash
# In .env.docker
DEBUG=False
```

### 4. Set Resource Limits
Edit docker-compose.yml:
```yaml
services:
  app:
    deploy:
      resources:
        limits:
          cpus: '1.0'
          memory: 512M
```

### 5. Use Environment-Specific Configs
```bash
# .env.production
# .env.staging
# .env.development

docker-compose --env-file .env.production up -d
```

---

## 🚀 Deployment Options

### Option 1: Docker Swarm
```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c docker-compose.yml ticket
```

### Option 2: Kubernetes
Create manifest files (not included):
```yaml
# app-deployment.yaml
# postgres-statefulset.yaml
# services.yaml
```

### Option 3: Docker Registry (Docker Hub)
```bash
# Tag image
docker tag ticket-support-system:latest username/ticket-support:1.0.0

# Push to registry
docker push username/ticket-support:1.0.0

# Pull on another machine
docker pull username/ticket-support:1.0.0
```

### Option 4: Cloud Services
- **AWS ECS** - Container orchestration
- **Google Cloud Run** - Serverless containers
- **Azure Container Instances** - On-demand containers
- **DigitalOcean App Platform** - Simple deployment
- **Heroku** - Deploy from Docker images

---

## 📚 Helper Scripts Usage

### Using docker-start.sh (Linux/macOS)

```bash
# Start services
./docker-start.sh start

# Stop services
./docker-start.sh stop

# Restart services
./docker-start.sh restart

# View status
./docker-start.sh status

# View logs
./docker-start.sh logs
./docker-start.sh logs app    # App logs only
./docker-start.sh logs -f postgres  # Database logs

# Create admin user
./docker-start.sh seed

# Access shell
./docker-start.sh bash

# Access database
./docker-start.sh db

# Clean everything
./docker-start.sh clean

# Rebuild images
./docker-start.sh build

# View help
./docker-start.sh help
```

### Using docker-start.bat (Windows)

```cmd
# Start services
docker-start.bat start

# Stop services
docker-start.bat stop

# View logs
docker-start.bat logs

# Create admin user
docker-start.bat seed

# Clean everything
docker-start.bat clean
```

---

## 🆘 Common Issues & Solutions

### Issue: "Port already in use"
```bash
# Solution 1: Change port in .env.docker
APP_PORT=8001

# Solution 2: Kill process using port
lsof -i :8000
kill -9 <PID>

# Solution 3: Use different port
docker-compose -p ticket2 up -d
```

### Issue: "Cannot connect to Docker daemon"
```bash
# Linux
sudo systemctl start docker

# macOS
open /Applications/Docker.app

# Windows
Launch Docker Desktop from Start Menu
```

### Issue: "Database connection refused"
```bash
# Check postgres is healthy
docker-compose exec postgres pg_isready -U husain

# View logs
docker-compose logs postgres

# Restart postgres
docker-compose restart postgres
```

### Issue: "Permission denied" (Linux)
```bash
# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Or use sudo
sudo docker-compose up -d
```

### Issue: "Out of disk space"
```bash
# Check space
docker system df

# Clean up
docker system prune -a --volumes
docker image prune -a
```

---

## 🎓 Next Steps

1. **Start the services:** `./docker-start.sh start` (or docker-compose up -d)
2. **Access the application:** http://localhost:8000
3. **Create admin user:** `./docker-start.sh seed`
4. **Login:** admin / admin123
5. **Generate API key:** Use the web interface or API
6. **Review logs:** `./docker-start.sh logs -f`
7. **Read DOCKER_GUIDE.md** for advanced topics

---

## 📖 Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [PostgreSQL Docker Hub](https://hub.docker.com/_/postgres)
- [Nginx Docker Hub](https://hub.docker.com/_/nginx)

---

**Created:** 2025-12-14  
**Project:** Ticket Support System  
**Docker Version:** 3.8+  
**Compose Version:** 1.29+

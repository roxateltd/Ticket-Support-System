# Docker Setup Guide

## Prerequisites

- Docker Desktop (v20.10+) or Docker Engine
- Docker Compose (v1.29+)
- Git

## Quick Start

### 1. Clone/Navigate to Project
```bash
cd /path/to/Ticket-Support-System
```

### 2. Build and Run Containers
```bash
# Build images and start all services
docker-compose up -d

# Output:
# Creating ticket_postgres ... done
# Creating ticket_app ... done
# Creating ticket_nginx ... done
```

### 3. Verify Services are Running
```bash
docker-compose ps

# Output:
# NAME               COMMAND                      SERVICE    STATUS
# ticket_postgres    "docker-entrypoint.s…"      postgres   Up 2 minutes (healthy)
# ticket_app         "python -m uvicorn a…"      app        Up 1 minute
# ticket_nginx       "nginx -g daemon off…"      nginx      Up 1 minute
```

### 4. Initialize Database (First Time Only)
```bash
# Seed admin user into the database
docker-compose exec app python seed_admin.py

# Output:
# ✅ Admin user created successfully!
#    Username: admin
#    Password: admin123
```

### 5. Access the Application

| Service | URL | Purpose |
|---------|-----|---------|
| **Ticket App** | http://localhost:8000 | Main application |
| **Nginx** | http://localhost | Web server (reverse proxy) |
| **API Docs** | http://localhost:8000/docs | Swagger UI |
| **Database** | localhost:5432 | PostgreSQL (for clients) |

---

## Configuration

### Using Environment Variables

Edit `.env.docker` to customize settings:

```bash
# Database
DB_USER=husain
DB_PASSWORD=TT%%oo77
DB_NAME=ticket
DB_PORT=5432

# Application
APP_PORT=8000
DEBUG=False

# JWT
JWT_SECRET_KEY=your-secret-key-change-in-production
```

Start with custom env file:
```bash
docker-compose --env-file .env.docker up -d
```

### Custom Configuration

1. **Database credentials** → Edit `DB_USER`, `DB_PASSWORD` in `.env.docker`
2. **Application port** → Change `APP_PORT` in `.env.docker`
3. **JWT secret** → Set strong `JWT_SECRET_KEY` in `.env.docker`
4. **Debug mode** → Set `DEBUG=True` for development

---

## Common Commands

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f app
docker-compose logs -f postgres
docker-compose logs -f nginx
```

### Execute Commands Inside Container
```bash
# Access FastAPI app shell
docker-compose exec app bash

# Run Python commands
docker-compose exec app python seed_admin.py
docker-compose exec app python create_admin.py

# Access PostgreSQL CLI
docker-compose exec postgres psql -U husain -d ticket
```

### Stop Services
```bash
# Stop but keep containers
docker-compose stop

# Stop and remove containers
docker-compose down

# Stop and remove everything including volumes
docker-compose down -v
```

### Restart Services
```bash
# Restart all services
docker-compose restart

# Restart specific service
docker-compose restart app
```

### Rebuild Images
```bash
# Rebuild after code changes
docker-compose up -d --build

# Rebuild specific service
docker-compose up -d --build app
```

---

## Docker Images

### FastAPI Application Image

**Name:** `ticket-support-system:latest`

**Size:** ~150MB

**Base:** `python:3.13-slim`

**Includes:**
- FastAPI application
- All Python dependencies
- Uvicorn ASGI server
- PostgreSQL client tools

**Build:**
```bash
docker build -t ticket-support-system:latest .
```

**Run Standalone:**
```bash
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql://user:pass@postgres:5432/ticket \
  ticket-support-system:latest
```

### PostgreSQL Image

**Name:** `postgres:17-alpine`

**Size:** ~80MB

**From:** Docker Hub (Official)

**Ports:** 5432 (internal) → 5432 (host)

**Volumes:** `postgres_data:/var/lib/postgresql/data`

---

## Volumes

### postgres_data
- **Type:** Named volume
- **Purpose:** Persist PostgreSQL data
- **Location:** Docker managed (varies by OS)
- **Size:** Grows with data

**View volume info:**
```bash
docker volume ls
docker volume inspect ticket_postgres_data
```

**Backup database:**
```bash
docker-compose exec postgres pg_dump -U husain -d ticket > backup.sql
```

**Restore database:**
```bash
docker-compose exec -T postgres psql -U husain -d ticket < backup.sql
```

---

## Networking

### Network: ticket_network
- **Type:** Bridge network
- **Purpose:** Allows services to communicate
- **Services:** postgres, app, nginx

**Service DNS:**
- `postgres:5432` - PostgreSQL connection from app
- `app:8000` - FastAPI app connection from nginx
- `nginx:80` - Nginx reverse proxy

---

## Health Checks

### PostgreSQL Health Check
```bash
docker-compose exec postgres pg_isready -U husain
```

**Status:**
- ✅ "accepting connections" = Healthy
- ❌ "rejecting connections" = Unhealthy

### FastAPI Health Check
```bash
curl http://localhost:8000/docs
```

### Nginx Health Check
```bash
curl http://localhost/health
```

---

## Troubleshooting

### Issue: Port Already in Use
```bash
# Error: bind: address already in use
# Solution: Change port in .env.docker or stop conflicting container

# Find service using port
lsof -i :8000

# Kill process (Linux/Mac)
kill -9 <PID>

# Or change port in .env.docker
APP_PORT=8001
```

### Issue: Database Connection Failed
```bash
# Check postgres health
docker-compose exec postgres pg_isready -U husain

# View postgres logs
docker-compose logs postgres

# Restart postgres
docker-compose restart postgres
```

### Issue: Permission Denied
```bash
# If using Linux and getting permission errors:
sudo usermod -aG docker $USER
# Then logout and login again
```

### Issue: Database Already Exists
```bash
# If seeding fails due to existing data:
# Option 1: Reset database
docker-compose down -v  # Remove all data
docker-compose up -d
docker-compose exec app python seed_admin.py

# Option 2: Connect and delete user
docker-compose exec postgres psql -U husain -d ticket
# In psql:
# DELETE FROM users WHERE username = 'admin';
# \q
```

### Issue: Container Won't Start
```bash
# View detailed logs
docker-compose logs app

# Rebuild container
docker-compose down
docker-compose up -d --build

# Check Docker daemon
docker system info
```

---

## Security Best Practices

### 1. Change Default Credentials
```bash
# Edit .env.docker
DB_USER=newuser
DB_PASSWORD=VeryStrongPassword123!
JWT_SECRET_KEY=YourSecureKeyHere
```

### 2. Use SSL/TLS for Production
```bash
# Enable SSL in nginx.conf (uncomment section)
# Provide certificate files in ./ssl/ directory
# Create directories:
mkdir -p ssl
# Copy or generate certificates:
# ssl/cert.pem - Certificate
# ssl/key.pem - Private key
```

### 3. Set DEBUG=False for Production
```bash
# In .env.docker
DEBUG=False
```

### 4. Regular Backups
```bash
# Automated backup script
#!/bin/bash
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
docker-compose exec -T postgres pg_dump -U husain -d ticket > backups/ticket_$TIMESTAMP.sql
```

### 5. Resource Limits
Add to docker-compose.yml:
```yaml
services:
  app:
    deploy:
      resources:
        limits:
          cpus: '1.0'
          memory: 512M
        reservations:
          cpus: '0.5'
          memory: 256M
```

---

## Production Deployment

### Docker Registry (Docker Hub)
```bash
# Build with registry tag
docker build -t yourusername/ticket-support:1.0.0 .

# Push to registry
docker login
docker push yourusername/ticket-support:1.0.0

# Pull on production
docker pull yourusername/ticket-support:1.0.0
```

### Production docker-compose.yml

```yaml
services:
  app:
    image: yourusername/ticket-support:1.0.0
    restart: always
    environment:
      DEBUG: "False"
      DATABASE_URL: postgresql://...
    deploy:
      resources:
        limits:
          memory: 512M
```

### Using Environment Files
```bash
# .env.production
DB_USER=prod_user
DB_PASSWORD=SecurePassword123!
JWT_SECRET_KEY=YourProductionSecretKey
DEBUG=False

# Deploy
docker-compose --env-file .env.production up -d
```

---

## Docker Statistics

### View Resource Usage
```bash
docker stats

# Output:
# CONTAINER ID    NAME           CPU%    MEM USAGE / LIMIT
# abc123...       ticket_app     0.5%    156MiB / 1GiB
# def456...       ticket_postgres 1.2%   245MiB / 1GiB
```

### View Container Info
```bash
docker inspect ticket_app
```

---

## Advanced Usage

### Override docker-compose.yml
```bash
# Create docker-compose.override.yml for local development
cat > docker-compose.override.yml << EOF
version: '3.8'
services:
  app:
    command: python -m uvicorn app.main:app --reload --host 0.0.0.0
EOF
```

### Multiple Environments
```bash
# Development
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d

# Production
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### Scaling Services
```bash
# Run multiple app instances (requires load balancer)
docker-compose up -d --scale app=3
```

---

## Support

For issues:
1. Check logs: `docker-compose logs`
2. Verify services: `docker-compose ps`
3. Test connections: `docker-compose exec app ping postgres`
4. View events: `docker events`

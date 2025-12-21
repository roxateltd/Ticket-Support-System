# 🚀 Getting Started with Ticket Support System

Welcome! This guide will walk you through setting up and running the Ticket Support System in just a few minutes.

## ⏱️ Quick Overview
- **Setup Time**: 5-10 minutes
- **Requirements**: Docker, Docker Compose, Git
- **Difficulty**: Beginner-friendly

---

## 📋 Pre-Flight Checklist

Before you start, make sure you have:

- [ ] Git installed (`git --version`)
- [ ] Docker installed (`docker --version`)
- [ ] Docker Compose installed (`docker-compose --version`)
- [ ] 2GB+ free disk space
- [ ] Terminal/Command Prompt open
- [ ] This guide open for reference

**Don't have Docker?** → See [Installing Docker](#installing-docker)

---

## 🎯 Step-by-Step Setup

### Step 1: Navigate to Project Directory ✅

```bash
cd /path/to/Ticket-Support-System
```

**Verify:** You should see these files:
```
README.md
requirements.txt
docker-compose.yml
Dockerfile
```

---

### Step 2: Understand the Project Structure ✅

Take 2 minutes to understand what you have:

| Folder | Purpose |
|--------|---------|
| `docs/` | 📚 Documentation (read these!) |
| `scripts/` | 🔧 Helper scripts |
| `app/` | 🧠 FastAPI source code |
| `templates/` | 🎨 HTML pages |
| `static/` | 📦 CSS, JavaScript, images |

**First-timers:** Start with `docs/DOCKER_INSTALL.md`

---

### Step 3: Review Configuration ✅

Copy the environment template:

```bash
cp .env.example .env
```

This creates your local configuration. The `.env` file:
- ✅ Contains database credentials
- ✅ Sets up JWT secrets
- ✅ Configures the application
- ⛔ Is NOT tracked by git (for security)

**Verify:** You should now have a `.env` file

---

### Step 4: Start Docker Containers 🐳

**Linux/macOS:**
```bash
./scripts/docker-start.sh start
```

**Windows:**
```bash
scripts/docker-start.bat start
```

**Using Make (All platforms):**
```bash
make docker-start
```

**What happens:**
- Downloads Docker images (first time only) ~2-3 minutes
- Creates PostgreSQL container
- Creates FastAPI container
- Starts Nginx reverse proxy
- Sets up networking

**Expected output:**
```
Starting ticket-db ... done
Starting ticket-app ... done
Starting ticket-nginx ... done
```

---

### Step 5: Wait for Containers to Be Ready ✅

Give it 30-60 seconds:

```bash
# Check container status
docker-compose ps
```

**All containers should show "Up":**
```
NAME                COMMAND             STATUS
ticket-db           postgres            Up 2 minutes
ticket-app          uvicorn ...         Up 1 minute
ticket-nginx        nginx               Up 1 minute
```

---

### Step 6: Create Admin User 👤

Create the default admin account:

```bash
python scripts/seed_admin.py
```

**Or using Make:**
```bash
make admin-create
```

**Default credentials:**
- Username: `admin`
- Password: `admin123` (Change this in production!)
- Email: `admin@example.com`

**Output should show:**
```
✅ Admin user created successfully!
Username: admin
Email: admin@example.com
```

---

### Step 7: Access the Application 🌐

Open your browser and visit:

| URL | Purpose |
|-----|---------|
| **http://localhost** | 🌐 Web Interface |
| **http://localhost/api** | 🔌 API Base URL |
| **http://localhost/docs** | 📚 API Documentation (Swagger) |

---

### Step 8: Log In ✅

1. Go to **http://localhost**
2. Click "Login"
3. Enter credentials:
   - Username: `admin`
   - Password: `admin123`
4. Click "Sign In"

**Success!** You should see the dashboard.

---

## 🎓 Next Steps

Now that you're running, what would you like to do?

### 📖 Learn the System
```bash
cat docs/API_KEY_GUIDE.md          # API keys and authentication
cat docs/DOCKER_GUIDE.md           # Advanced Docker operations
cat PROJECT_STRUCTURE.md           # Project directory map
```

### 🔑 Generate API Keys

1. Log in as admin
2. Go to "Settings" → "API Keys"
3. Click "Generate New Key"
4. Copy your API key (keep it secret!)
5. Use it in your applications

### 🧪 Test an API Endpoint

```bash
# Get your API key first, then:

curl -H "X-API-Key: YOUR_API_KEY" \
  http://localhost/api/tickets

# Or use the Swagger UI:
# Visit http://localhost/docs
```

### 🛠️ Useful Commands

```bash
# View logs
make docker-logs

# Restart containers
make docker-restart

# Stop everything
make docker-stop

# Shell access to FastAPI container
make docker-shell

# See all available commands
make help
```

---

## 🔒 Security Checklist

Before deploying to production:

- [ ] Change admin password (login → Settings → Change Password)
- [ ] Update `.env` with strong `SECRET_KEY`
- [ ] Change database credentials
- [ ] Use HTTPS in production
- [ ] Set `DEBUG=False` in production
- [ ] Rotate API keys regularly
- [ ] Never commit `.env` to git
- [ ] Review firewall rules
- [ ] Enable backups for database

---

## ❓ Troubleshooting

### Containers won't start

```bash
# Check Docker installation
docker --version
docker-compose --version

# Clean and restart
make docker-clean
make docker-start
```

### Port already in use

```bash
# Linux/macOS: Find what's using port 80
lsof -i :80

# Windows: Find what's using port 80
netstat -ano | findstr :80

# Kill the process and restart
make docker-restart
```

### Can't access http://localhost

1. Wait 60 seconds for containers to initialize
2. Check container status: `docker-compose ps`
3. Check logs: `make docker-logs`
4. Try: `http://localhost:8000` (direct to app)

### Forgot admin password

```bash
# Create a new admin user
python scripts/seed_admin.py
```

### Database connection error

1. Check `.env` file exists and has correct values
2. Restart PostgreSQL: `make docker-restart`
3. Check logs: `make docker-logs`

### Out of disk space

```bash
# Clean Docker resources
docker system prune -a
```

---

## 📚 Documentation

When you need help, check these:

| Document | When to Read |
|----------|--------------|
| `README.md` | Project overview |
| `docs/DOCKER_INSTALL.md` | Setup & deployment |
| `docs/DOCKER_GUIDE.md` | Advanced Docker |
| `docs/API_KEY_GUIDE.md` | API & authentication |
| `PROJECT_STRUCTURE.md` | Directory structure |
| `CONTRIBUTING.md` | Contributing code |

---

## 🔄 Common Workflows

### Daily Development

```bash
# Start your day
make docker-start

# Make changes to code
# ...

# Test changes
make docker-restart

# Check logs if needed
make docker-logs

# End your day
make docker-stop
```

### Adding a New Feature

1. Read `CONTRIBUTING.md`
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make changes
4. Test: `make lint && make test`
5. Commit: `git commit -m "feat(scope): description"`
6. Push and create PR

### Deploying to Production

1. Read `docs/DOCKER_INSTALL.md`
2. Update `.env` with production values
3. Change `DEBUG=False`
4. Use strong credentials
5. Set up SSL/TLS
6. Configure backups
7. Deploy with `docker-compose up -d`

---

## 🆘 Still Need Help?

### Checklist for Getting Help

- [ ] Read the relevant documentation
- [ ] Checked container logs (`make docker-logs`)
- [ ] Restarted containers (`make docker-restart`)
- [ ] Searched for your error in documentation
- [ ] Checked project's GitHub Issues

### Resources

- 📖 **Documentation**: `docs/` folder
- 🐛 **Bug Reports**: GitHub Issues
- 💬 **Questions**: Check existing issues/discussions
- 🆘 **Emergency**: Check `CONTRIBUTING.md` for support contacts

---

## ✅ Success Checklist

You've successfully set up Ticket Support System when:

- [ ] Docker containers are running
- [ ] Can access http://localhost in browser
- [ ] Can log in with admin credentials
- [ ] Can see the dashboard
- [ ] API docs are visible at http://localhost/docs
- [ ] Can generate API keys
- [ ] Made first API call successfully

**Congratulations! 🎉 You're ready to go!**

---

## 📊 Quick Reference

### URLs
```
Web Interface:    http://localhost
API Endpoint:     http://localhost/api
API Docs:         http://localhost/docs
Direct App:       http://localhost:8000
```

### Default Credentials
```
Username: admin
Password: admin123
Email: admin@example.com
```

### Common Make Commands
```bash
make help              # Show all commands
make docker-start      # Start containers
make docker-stop       # Stop containers
make admin-create      # Create admin user
make docker-logs       # View logs
make clean             # Clean cache
```

### Keyboard Shortcuts
```
Ctrl+C             Stop running process
Ctrl+L             Clear terminal
make docker-logs   Follow logs (Ctrl+C to exit)
```

---

## 🎓 What's Next?

After you're comfortable:

1. **Explore the API**: Visit http://localhost/docs
2. **Create some data**: Add tickets, users, etc.
3. **Generate API keys**: Try authentication
4. **Read code**: Understand the structure
5. **Contribute**: See `CONTRIBUTING.md`

---

## 📞 Support

- **Questions?** Check the `docs/` folder
- **Problems?** See the [Troubleshooting](#troubleshooting) section
- **Contributing?** Read `CONTRIBUTING.md`
- **Bugs?** Report on GitHub Issues

---

**Welcome aboard! Happy coding! 🚀**

*Last Updated: December 14, 2025*
*Version: 1.0.0*

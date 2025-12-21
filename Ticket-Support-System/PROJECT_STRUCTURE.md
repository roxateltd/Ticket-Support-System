# Project Structure

```
Ticket-Support-System/
│
├── 📚 Documentation (Root - Main Guides)
│   ├── README.md                    # Main project documentation
│   ├── requirements.txt             # Python dependencies
│   ├── .env.example                 # Example environment variables
│   ├── .gitignore                   # Git ignore rules
│   └── .env                         # Local environment (not in git)
│
├── 🐳 Docker Configuration
│   ├── Dockerfile                   # Container image specification
│   ├── docker-compose.yml           # Multi-container orchestration
│   ├── .dockerignore                # Docker build exclusions
│   ├── .env.docker                  # Docker environment variables
│   └── nginx.conf                   # Nginx reverse proxy config
│
├── 📖 docs/                          # Documentation folder
│   ├── DOCKER_INSTALL.md            # Docker setup guide (start here!)
│   ├── DOCKER_GUIDE.md              # Advanced Docker operations
│   ├── API_KEY_GUIDE.md             # API key documentation
│   └── API_KEY_QUICK_START.md       # API key quick reference
│
├── 🚀 scripts/                       # Utility scripts
│   ├── seed_admin.py                # Create default admin user
│   ├── docker-start.sh              # Linux/macOS Docker helper
│   └── docker-start.bat             # Windows Docker helper
│
├── 🧠 app/                           # FastAPI application
│   ├── __init__.py                  # Package initialization
│   ├── main.py                      # FastAPI entry point
│   ├── config.py                    # Configuration settings
│   ├── database.py                  # Database connection
│   │
│   ├── models/                      # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   ├── user.py                  # User model + authentication
│   │   └── ticket.py                # Ticket model
│   │
│   ├── schemas/                     # Pydantic validation schemas
│   │   ├── __init__.py
│   │   ├── user.py                  # User schemas
│   │   └── ticket.py                # Ticket schemas
│   │
│   ├── services/                    # Business logic
│   │   ├── __init__.py
│   │   ├── auth_service.py          # Authentication & password hashing
│   │   ├── api_key_service.py       # API key management
│   │   └── ticket_service.py        # Ticket operations
│   │
│   ├── routes/                      # API endpoints
│   │   ├── __init__.py
│   │   ├── auth.py                  # Authentication endpoints
│   │   ├── tickets.py               # Ticket endpoints
│   │   └── pages.py                 # Frontend routes
│   │
│   └── utils/                       # Utility functions
│       ├── __init__.py
│       └── logger.py                # Logging configuration
│
├── 🎨 templates/                     # HTML templates
│   ├── base.html                    # Base template
│   ├── login.html                   # Login page
│   ├── dashboard.html               # Dashboard page
│   ├── tickets.html                 # Tickets management
│   └── index.html                   # Home page
│
├── 📦 static/                        # Static assets
│   ├── css/
│   │   └── main.css                 # Main stylesheet
│   ├── js/
│   │   ├── app.js                   # Main app logic
│   │   ├── dashboard.js             # Dashboard functionality
│   │   └── api.js                   # API client
│   └── images/                      # Images & icons
│
├── 📝 logs/                          # Application logs
│   └── app.log                       # Activity log
│
└── 🐍 venv/                          # Python virtual environment
    └── (Not included in git)
```

## 📋 File Descriptions

### Root Level
- **README.md** - Main documentation, features, and setup
- **requirements.txt** - All Python package dependencies
- **.env.example** - Template for environment variables
- **.env** - Local environment config (DO NOT commit)
- **.gitignore** - Files to exclude from git

### Docker Files
- **Dockerfile** - Builds FastAPI Docker image
- **docker-compose.yml** - Orchestrates PostgreSQL, FastAPI, Nginx
- **.dockerignore** - Files excluded from Docker build
- **.env.docker** - Docker-specific environment variables
- **nginx.conf** - Web server configuration

### Documentation (docs/)
- **DOCKER_INSTALL.md** ⭐ - Start here for Docker setup
- **DOCKER_GUIDE.md** - Advanced Docker operations
- **API_KEY_GUIDE.md** - Complete API key documentation
- **API_KEY_QUICK_START.md** - Quick API key reference

### Scripts (scripts/)
- **seed_admin.py** - Creates default admin user
- **docker-start.sh** - Linux/macOS automation
- **docker-start.bat** - Windows automation

### Application (app/)
- **main.py** - FastAPI app initialization
- **config.py** - Settings and configuration
- **database.py** - Database setup and sessions

### Models (app/models/)
- **user.py** - User database model + API key
- **ticket.py** - Ticket database model

### Schemas (app/schemas/)
- **user.py** - User request/response validation
- **ticket.py** - Ticket request/response validation

### Services (app/services/)
- **auth_service.py** - JWT, passwords, verification
- **api_key_service.py** - API key generation & validation
- **ticket_service.py** - Ticket CRUD operations

### Routes (app/routes/)
- **auth.py** - /api/auth/* endpoints
- **tickets.py** - /api/tickets/* endpoints
- **pages.py** - HTML page routes

### Utils (app/utils/)
- **logger.py** - Structured logging setup

### Templates (templates/)
- **base.html** - Shared template layout
- **login.html** - Login form
- **dashboard.html** - Main dashboard
- **tickets.html** - Ticket list/management
- **index.html** - Home page

### Static (static/)
- **css/main.css** - Styles
- **js/app.js** - Frontend app logic
- **js/dashboard.js** - Dashboard features
- **js/api.js** - API client utilities
- **images/** - Icons and images

## 🚀 Quick Navigation

### Want to...
- **Setup locally**: See `docs/DOCKER_INSTALL.md`
- **Deploy to cloud**: See `docs/DOCKER_GUIDE.md`
- **Use API keys**: See `docs/API_KEY_GUIDE.md`
- **Quick API reference**: See `docs/API_KEY_QUICK_START.md`
- **Start Docker**: Run `scripts/docker-start.sh` or `.bat`
- **Create admin user**: Run `scripts/seed_admin.py`

### Project Folders Summary

| Folder | Purpose | Files |
|--------|---------|-------|
| `docs/` | All documentation | 4 guides |
| `scripts/` | Automation & setup | 3 scripts |
| `app/` | FastAPI application | 20+ files |
| `templates/` | HTML pages | 5 templates |
| `static/` | CSS, JS, images | 10+ assets |
| `logs/` | Application logs | app.log |
| `venv/` | Python packages | (not in git) |

## 🎯 Entry Points

### Development
```bash
cd scripts
python ../app/main.py
# or
python -m uvicorn app.main:app --reload
```

### Docker
```bash
./scripts/docker-start.sh start  # Linux/macOS
scripts/docker-start.bat start   # Windows
```

### Admin Setup
```bash
python scripts/seed_admin.py
```

## 📊 Statistics
- **Python Files**: ~20
- **HTML Templates**: 5
- **Static Assets**: 10+
- **Configuration Files**: 5
- **Documentation**: 4 guides
- **Scripts**: 3 helpers

---
*Last updated: December 14, 2025*

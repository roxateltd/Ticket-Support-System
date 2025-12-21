# HR Support Ticket System

A comprehensive FastAPI-based backend system for managing HR support tickets with role-based access control, employee management, and dashboard analytics.

## Features

- **JWT Authentication** with role-based access control (Admin, HR, Employee)
- **Employee Management** with full CRUD operations
- **Ticket System** for HR support requests
- **Dashboard Analytics** with statistics and reporting
- **Production Ready** with Docker, monitoring, and security features
- **API Documentation** with OpenAPI/Swagger
- **Rate Limiting** and security middleware
- **Database Backup/Restore** capabilities

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL
- Docker (optional)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd hr_system
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

5. **Run database migrations**
   ```bash
   # The application will create tables automatically on startup
   ```

6. **Start the application**
   ```bash
   # Development
   uvicorn app.main:app --reload

   # Production
   ./start.sh
   ```

The API will be available at `http://localhost:8000`

## API Documentation

When running in development mode (`DEBUG=True`), API documentation is available at:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI JSON**: `http://localhost:8000/openapi.json`

## Authentication

The system uses JWT tokens for authentication. Default users:

- **Admin**: username: `admin`, password: `admin123`
- **HR User**: username: `hr_user`, password: `hr123`

### Authentication Flow

1. **Login** to receive JWT token
2. **Include token** in `Authorization: Bearer <token>` header
3. **Token expires** in 30 minutes, use refresh endpoint

## User Roles & Permissions

### Admin
- Full system access
- User management
- All employee and ticket operations

### HR (Human Resources)
- Employee management (CRUD)
- Ticket management (all operations)
- Dashboard access
- Statistics and reporting

### Employee
- View own profile
- Create and view own tickets
- Limited dashboard access

## API Endpoints

### Authentication
- `POST /auth/login` - User login
- `POST /auth/register` - Register new HR user (Admin only)
- `GET /auth/me` - Get current user info
- `POST /auth/refresh-token` - Refresh JWT token

### Employees
- `POST /employees/` - Create employee (HR/Admin)
- `GET /employees/` - List employees (HR/Admin)
- `GET /employees/{id}` - Get employee details (HR/Admin)
- `PUT /employees/{id}` - Update employee (HR/Admin)
- `DELETE /employees/{id}` - Deactivate employee (HR/Admin)
- `GET /employees/me/profile` - Get own profile (Employee)
- `GET /employees/me/dashboard` - Get employee dashboard (Employee)

### Tickets
- `POST /tickets/employee/{employee_id}` - Create ticket (HR/Admin)
- `GET /tickets/` - List all tickets (HR/Admin)
- `GET /tickets/{id}` - Get ticket details (HR/Admin)
- `PUT /tickets/{id}` - Update ticket (HR/Admin)
- `DELETE /tickets/{id}` - Delete ticket (HR/Admin)
- `GET /tickets/my/tickets` - Get own tickets (Employee)

### HR Dashboard
- `GET /hr/stats` - System statistics
- `GET /hr/tickets/status-distribution` - Ticket status breakdown
- `GET /hr/tickets/priority-distribution` - Ticket priority breakdown
- `GET /hr/employees/overview` - Employee overview
- `GET /hr/tickets/recent` - Recent tickets
- `GET /hr/tickets/management-table` - Management table data

### System
- `GET /` - API information
- `GET /health` - Basic health check
- `GET /health/detailed` - Detailed health check
- `GET /metrics` - Prometheus metrics

## Docker Deployment

### Development
```bash
docker-compose up
```

### Production
```bash
docker-compose -f docker-compose.yml up -d
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | Required | PostgreSQL connection string |
| `SECRET_KEY` | Required | JWT secret key |
| `DEBUG` | `False` | Enable debug mode |
| `CORS_ORIGINS` | `http://localhost:3000,http://localhost:8080` | Allowed CORS origins |
| `ALLOWED_HOSTS` | `yourdomain.com` | Allowed hosts (production) |
| `FORCE_HTTPS` | `False` | Force HTTPS redirects |
| `LOG_LEVEL` | `INFO` | Logging level |

## Database Schema

### Tables
- `employees` - Employee information
- `tickets` - Support tickets
- `hr_users` - HR system users

### Key Relationships
- Tickets belong to Employees
- HR Users manage Employees and Tickets

## Security Features

- **JWT Authentication** with expiration
- **Role-based Access Control** (RBAC)
- **Rate Limiting** (100 requests/minute)
- **CORS Protection**
- **Security Headers** (HSTS, CSP, X-Frame-Options)
- **Input Validation** and sanitization
- **SQL Injection Prevention**

## Monitoring & Analytics

- **Prometheus Metrics** for monitoring
- **Health Checks** for service availability
- **Request Logging** and tracking
- **Database Connection Monitoring**

## Backup & Recovery

### Automated Backup
```bash
./backup.sh
```

### Restore from Backup
```bash
./restore.sh backup_file.sql.gz
```

## Development

### Project Structure
```
hr_system/
├── app/
│   ├── main.py              # FastAPI application
│   ├── database.py          # Database configuration
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── routes/              # API route handlers
│   ├── services/            # Business logic
│   └── utils/               # Utilities
├── requirements.txt         # Python dependencies
├── Dockerfile              # Container configuration
├── docker-compose.yml      # Development environment
└── start.sh               # Production startup script
```

### Running Tests
```bash
pytest
```

### Code Formatting
```bash
black .
isort .
```

## Production Deployment

1. **Set environment variables** for production
2. **Use Docker** for containerization
3. **Configure nginx** reverse proxy
4. **Set up SSL certificates**
5. **Configure systemd** service
6. **Set up monitoring** and alerts

## API Response Standards

All API responses follow consistent JSON structures:

### Success Response
```json
{
  "id": "uuid",
  "field1": "value1",
  "created_at": "2025-12-20T10:00:00Z"
}
```

### Paginated Response
```json
{
  "items": [...],
  "total": 150,
  "skip": 0,
  "limit": 100
}
```

### Error Response
```json
{
  "detail": "Error message",
  "type": "error_type",
  "timestamp": "2025-12-20T10:00:00Z"
}
```

## Frontend Integration

See `FRONTEND_INTEGRATION_GUIDE.md` for detailed frontend integration instructions, including:

- Authentication flow implementation
- API integration patterns
- Mock data for development
- React hooks and components examples

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions:
- Check the API documentation at `/docs`
- Review the integration guide
- Create an issue in the repository

---

**Version**: 1.0.0
**Last Updated**: December 20, 2025
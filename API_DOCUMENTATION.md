# HR Support Ticket System API Documentation

## Overview

The HR Support Ticket System provides a RESTful API for managing HR support tickets, employee information, and HR dashboard functionality. The API uses JWT authentication and role-based access control.

**Base URL:** `http://localhost:8000` (development) / `https://api.yourdomain.com` (production)

**Authentication:** JWT Bearer tokens required for protected endpoints

## Authentication Endpoints

### POST /auth/login
Authenticate user and receive JWT token.

**Request Body:**
```json
{
  "username": "hr_user",
  "password": "password123"
}
```

**Response (200):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

**Error Responses:**
- 401: Incorrect username or password
- 401: Inactive user

### POST /auth/register
Register a new HR user (Admin only).

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "username": "new_hr_user",
  "email": "user@company.com",
  "password": "securepassword123",
  "role": "hr"
}
```

**Response (200):**
```json
{
  "id": "uuid-string",
  "username": "new_hr_user",
  "email": "user@company.com",
  "role": "hr",
  "is_active": true,
  "created_at": "2025-12-20T10:00:00Z"
}
```

### GET /auth/me
Get current user information.

**Headers:** `Authorization: Bearer <token>`

**Response (200):**
```json
{
  "id": "uuid-string",
  "username": "hr_user",
  "email": "user@company.com",
  "role": "hr",
  "is_active": true,
  "created_at": "2025-12-20T10:00:00Z"
}
```

### POST /auth/refresh-token
Refresh JWT access token.

**Headers:** `Authorization: Bearer <token>`

**Response (200):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

## Employee Management Endpoints

### POST /employees/
Create a new employee (HR/Admin only).

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "job_number": "EMP001",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@company.com",
  "department": "Engineering",
  "position": "Software Engineer",
  "hire_date": "2025-01-15",
  "phone": "+1234567890",
  "address": "123 Main St, City, State"
}
```

**Response (200):**
```json
{
  "id": "uuid-string",
  "job_number": "EMP001",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@company.com",
  "department": "Engineering",
  "position": "Software Engineer",
  "hire_date": "2025-01-15",
  "phone": "+1234567890",
  "address": "123 Main St, City, State",
  "is_active": true,
  "created_at": "2025-12-20T10:00:00Z",
  "updated_at": "2025-12-20T10:00:00Z"
}
```

### GET /employees/
List employees with pagination and search (HR/Admin only).

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
- `skip` (int, default: 0): Number of records to skip
- `limit` (int, default: 100, max: 100): Number of records to return
- `search` (string, optional): Search term for name, email, or job number

**Response (200):**
```json
{
  "items": [
    {
      "id": "uuid-string",
      "job_number": "EMP001",
      "first_name": "John",
      "last_name": "Doe",
      "email": "john.doe@company.com",
      "department": "Engineering",
      "position": "Software Engineer",
      "hire_date": "2025-01-15",
      "phone": "+1234567890",
      "address": "123 Main St, City, State",
      "is_active": true,
      "created_at": "2025-12-20T10:00:00Z",
      "updated_at": "2025-12-20T10:00:00Z"
    }
  ],
  "total": 1,
  "skip": 0,
  "limit": 100
}
```

### GET /employees/{employee_id}
Get specific employee details (HR/Admin only).

**Headers:** `Authorization: Bearer <token>`

**Response (200):** Same as employee creation response.

### PUT /employees/{employee_id}
Update employee information (HR/Admin only).

**Headers:** `Authorization: Bearer <token>`

**Request Body:** (same as creation, all fields optional)

**Response (200):** Updated employee object.

### DELETE /employees/{employee_id}
Deactivate employee (HR/Admin only).

**Headers:** `Authorization: Bearer <token>`

**Response (200):**
```json
{
  "message": "Employee deactivated successfully"
}
```

### GET /employees/me/profile
Get current employee's own profile (Employee only).

**Headers:** `Authorization: Bearer <token>`

**Response (200):** Employee object (same format).

### GET /employees/me/dashboard
Get employee dashboard data (Employee only).

**Headers:** `Authorization: Bearer <token>`

**Response (200):**
```json
{
  "profile": { /* employee object */ },
  "recent_tickets": [ /* ticket objects */ ],
  "statistics": {
    "total_tickets": 5,
    "open_tickets": 2,
    "resolved_tickets": 3
  }
}
```

## Ticket Management Endpoints

### POST /tickets/employee/{employee_id}
Create a new ticket for an employee (HR/Admin only).

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "title": "Request for leave approval",
  "description": "I would like to request 5 days of annual leave from Dec 25-29, 2025",
  "priority": "medium",
  "category": "Leave Request"
}
```

**Response (200):**
```json
{
  "id": "uuid-string",
  "employee_id": "uuid-string",
  "title": "Request for leave approval",
  "description": "I would like to request 5 days of annual leave from Dec 25-29, 2025",
  "status": "open",
  "priority": "medium",
  "category": "Leave Request",
  "created_at": "2025-12-20T10:00:00Z",
  "updated_at": "2025-12-20T10:00:00Z",
  "is_deleted": false
}
```

### GET /tickets/
List all tickets with filtering (HR/Admin only).

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
- `skip` (int, default: 0)
- `limit` (int, default: 100, max: 100)
- `status` (string, optional): Filter by status
- `priority` (string, optional): Filter by priority
- `employee_id` (uuid, optional): Filter by employee

**Response (200):**
```json
{
  "items": [ /* ticket objects */ ],
  "total": 10,
  "skip": 0,
  "limit": 100
}
```

### GET /tickets/{ticket_id}
Get specific ticket details (HR/Admin only).

**Headers:** `Authorization: Bearer <token>`

**Response (200):** Ticket object with employee information.

### PUT /tickets/{ticket_id}
Update ticket information (HR/Admin only).

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "status": "in_progress",
  "priority": "high",
  "notes": "Approved, processing leave request"
}
```

**Response (200):** Updated ticket object.

### DELETE /tickets/{ticket_id}
Soft delete ticket (HR/Admin only).

**Headers:** `Authorization: Bearer <token>`

**Response (200):**
```json
{
  "message": "Ticket deleted successfully"
}
```

### GET /tickets/my/tickets
Get current employee's tickets (Employee only).

**Headers:** `Authorization: Bearer <token>`

**Response (200):** Array of ticket objects.

## HR Dashboard Endpoints

### GET /hr/stats
Get overall system statistics (HR/Admin only).

**Headers:** `Authorization: Bearer <token>`

**Response (200):**
```json
{
  "total_employees": 150,
  "active_employees": 145,
  "total_tickets": 234,
  "open_tickets": 45,
  "resolved_tickets": 189,
  "avg_resolution_time": 3.2
}
```

### GET /hr/tickets/status-distribution
Get ticket status distribution (HR/Admin only).

**Response (200):**
```json
{
  "open": 45,
  "in_progress": 12,
  "resolved": 177,
  "closed": 12
}
```

### GET /hr/tickets/priority-distribution
Get ticket priority distribution (HR/Admin only).

**Response (200):**
```json
{
  "low": 89,
  "medium": 123,
  "high": 22
}
```

### GET /hr/employees/overview
Get employee overview data (HR/Admin only).

**Response (200):**
```json
{
  "departments": [
    {"name": "Engineering", "count": 45},
    {"name": "HR", "count": 12}
  ],
  "recent_hires": [ /* employee objects */ ]
}
```

### GET /hr/tickets/recent
Get recent tickets (HR/Admin only).

**Query Parameters:**
- `limit` (int, default: 10)

**Response (200):** Array of recent ticket objects.

### GET /hr/tickets/management-table
Get tickets for management table view (HR/Admin only).

**Query Parameters:**
- `skip`, `limit`, `status`, `priority`, `search`

**Response (200):** Paginated ticket list with employee details.

## System Endpoints

### GET /
Basic API information.

**Response (200):**
```json
{
  "message": "HR Support Ticket System API",
  "version": "1.0.0",
  "status": "running"
}
```

### GET /health
Basic health check.

**Response (200):**
```json
{
  "status": "healthy",
  "timestamp": 1734688800.123,
  "service": "HR Support Ticket System"
}
```

### GET /health/detailed
Detailed health check with database connectivity.

**Response (200):**
```json
{
  "status": "healthy",
  "database": "connected",
  "timestamp": 1734688800.123,
  "service": "HR Support Ticket System"
}
```

### GET /metrics
Prometheus metrics (for monitoring).

**Response (200):** Prometheus metrics format.

## Error Response Format

All error responses follow this standard format:

```json
{
  "detail": "Error message description"
}
```

Common HTTP status codes:
- 200: Success
- 400: Bad Request (validation errors)
- 401: Unauthorized (invalid/missing token)
- 403: Forbidden (insufficient permissions)
- 404: Not Found
- 422: Validation Error
- 429: Too Many Requests (rate limited)
- 500: Internal Server Error

## Pagination

List endpoints support pagination with the following response format:

```json
{
  "items": [ /* array of objects */ ],
  "total": 150,
  "skip": 0,
  "limit": 100
}
```

## Authentication Flow

1. **Login:** POST `/auth/login` with username/password
2. **Receive Token:** Store the JWT token from response
3. **Use Token:** Include `Authorization: Bearer <token>` header in all protected requests
4. **Refresh Token:** Use POST `/auth/refresh-token` when token expires (30 minutes)

## Rate Limiting

- 100 requests per minute per IP address
- Applied to all endpoints
- Returns 429 status code when exceeded

## Data Types

- **UUID:** String representation of UUID4
- **Date:** ISO 8601 format (YYYY-MM-DD)
- **DateTime:** ISO 8601 format with timezone (YYYY-MM-DDTHH:MM:SSZ)
- **Email:** Valid email address format
- **Phone:** String (validation may vary)

## Frontend Integration Notes

- All list endpoints support pagination
- Search functionality available on employee and ticket lists
- Real-time updates may be needed for ticket status changes
- File uploads not currently supported (may be added in future versions)
- CORS configured for common frontend ports (3000, 8080)
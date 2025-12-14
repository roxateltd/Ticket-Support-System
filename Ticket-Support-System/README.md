# Ticket Support System - FastAPI Backend

A comprehensive ticket support system built with FastAPI for managing customer support tickets in a call center environment.

## Features

✅ **Create Support Tickets** - Agents can create new tickets during calls
✅ **Manage Tickets** - Update status, priority, and other ticket details
✅ **Search & Filter** - Search by phone number, title, or customer name
✅ **Track Tickets** - Filter by department, status, and priority
✅ **Responsive UI** - Clean and intuitive user interface
✅ **Async Database** - Fast and non-blocking database operations
✅ **Input Validation** - Comprehensive validation using Pydantic
✅ **Error Handling** - Proper error responses and logging

## Project Structure

```
ticket-support-system/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app entry point
│   ├── config.py               # Configuration settings
│   ├── database.py             # Database connection & session management
│   ├── models/
│   │   ├── ticket.py          # Ticket SQLAlchemy model
│   │   └── user.py            # User SQLAlchemy model
│   ├── schemas/
│   │   ├── ticket.py          # Ticket Pydantic schemas
│   │   └── user.py            # User Pydantic schemas
│   ├── routes/
│   │   ├── tickets.py         # Ticket API endpoints
│   │   ├── auth.py            # Authentication endpoints
│   │   └── pages.py           # HTML page routes
│   ├── services/
│   │   ├── ticket_service.py  # Ticket business logic
│   │   └── auth_service.py    # Authentication logic
│   └── utils/
│       ├── logger.py          # Logging configuration
│       └── exceptions.py      # Custom exception classes
├── static/
│   ├── css/
│   │   └── main.css           # Main stylesheet
│   └── js/
│       ├── app.js             # Common API functions
│       ├── dashboard.js       # Dashboard page logic
│       ├── add_ticket.js      # Add ticket form logic
│       └── edit_ticket.js     # Edit ticket form logic
├── templates/
│   ├── base.html              # Base HTML template
│   ├── dashboard.html         # Dashboard page
│   ├── add_ticket.html        # Add ticket form
│   └── edit_ticket.html       # Edit ticket form
├── requirements.txt           # Python dependencies
├── .env.example              # Example environment variables
├── .gitignore               # Git ignore file
├── README.md                # This file
└── PROJECT_PLAN.md          # Detailed project plan & to-do list
```

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy (async), Pydantic
- **Database**: SQLite (development), PostgreSQL (production)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Authentication**: JWT tokens + API Keys
- **API Style**: RESTful
- **Containerization**: Docker & Docker Compose
- **Reverse Proxy**: Nginx

## Installation

### 1. Clone the Repository

```bash
cd /home/sami/Desktop/Ticket\ Support
```

### 2. Option A: Quick Start with Docker (Recommended)

```bash
# Linux/macOS
cd Ticket-Support-System
chmod +x docker-start.sh
./docker-start.sh start

# Windows
cd Ticket-Support-System
docker-start.bat start

# Manual Docker Compose
docker-compose up -d
docker-compose exec app python seed_admin.py
```

**Then access:**
- Web: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Database: localhost:5432

### 2. Option B: Traditional Setup

#### Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### Install Dependencies

```bash
pip install -r requirements.txt
```

#### Setup Environment Variables

```bash
cp .env.example .env
# Edit .env with your settings if needed
```

#### Run the Application

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The application will be available at: `http://localhost:8000`

## API Documentation

Once running, access the interactive API docs at:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## API Endpoints

### Tickets

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/tickets` | Create a new ticket |
| GET | `/api/tickets` | List all tickets (with pagination & filters) |
| GET | `/api/tickets/{ticket_id}` | Get ticket details |
| PUT | `/api/tickets/{ticket_id}` | Update ticket |
| PATCH | `/api/tickets/{ticket_id}/status` | Update ticket status |
| DELETE | `/api/tickets/{ticket_id}` | Close/delete ticket |

### Pages

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Dashboard page |
| GET | `/add-ticket` | Add new ticket page |
| GET | `/edit-ticket/{ticket_id}` | Edit ticket page |

## Ticket Data Model

```json
{
  "id": 1,
  "title": "Login issue",
  "department": "Technical Support",
  "description": "Cannot login to account",
  "status": "Open",
  "customer_name": "John Doe",
  "phone_number": "+1-123-456-7890",
  "email": "john@example.com",
  "priority": "High",
  "assigned_agent": null,
  "created_at": "2025-12-14T10:30:00",
  "updated_at": "2025-12-14T10:30:00"
}
```

## Query Parameters

### List Tickets

- `skip` (int): Number of tickets to skip (default: 0)
- `limit` (int): Number of tickets to return (default: 10, max: 100)
- `status` (str): Filter by status (Open, In Progress, Resolved, Closed)
- `department` (str): Filter by department
- `priority` (str): Filter by priority (Low, Medium, High, Urgent)
- `search` (str): Search by phone number, title, or customer name

Example:
```
GET /api/tickets?status=Open&department=Technical%20Support&limit=20
```

## Status Workflow

```
Open → In Progress → Resolved → Closed
                  → Closed
      → Closed
```

Valid transitions:
- Open: Can go to In Progress or Closed
- In Progress: Can go to Resolved or Closed
- Resolved: Can only go to Closed
- Closed: No transitions allowed (final state)

## Frontend Pages

### 1. Dashboard (`/`)
- View all support tickets in a table
- Filter by status, department, priority
- Search by phone number, ticket ID, or customer name
- Pagination support
- Quick actions: Edit and View

### 2. Add Ticket (`/add-ticket`)
- Create new support ticket
- Form validation
- Auto-redirect to dashboard on success
- Display error messages if validation fails

### 3. Edit Ticket (`/edit-ticket/{ticket_id}`)
- Edit existing ticket details
- Update ticket status
- Close/delete ticket
- Display ticket metadata (ID, created date)
- Form validation

## Database Schema

### Tickets Table

| Field | Type | Constraints |
|-------|------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO INCREMENT |
| title | VARCHAR(255) | NOT NULL |
| department | VARCHAR(50) | NOT NULL |
| description | TEXT | NOT NULL |
| status | VARCHAR(20) | NOT NULL, DEFAULT: 'Open' |
| customer_name | VARCHAR(255) | NOT NULL |
| phone_number | VARCHAR(20) | NOT NULL, INDEXED |
| email | VARCHAR(255) | NULLABLE |
| priority | VARCHAR(20) | NOT NULL, DEFAULT: 'Medium' |
| assigned_agent | INTEGER | NULLABLE, FOREIGN KEY |
| created_at | TIMESTAMP | NOT NULL |
| updated_at | TIMESTAMP | NOT NULL |

**Indexes**:
- `idx_ticket_id` on `id`
- `idx_phone_status` on `phone_number`, `status`
- `idx_department_status` on `department`, `status`

### Users Table

| Field | Type | Constraints |
|-------|------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO INCREMENT |
| username | VARCHAR(255) | UNIQUE, NOT NULL |
| email | VARCHAR(255) | UNIQUE, NOT NULL |
| password_hash | VARCHAR(255) | NOT NULL |
| role | VARCHAR(50) | NOT NULL, DEFAULT: 'Agent' |
| created_at | TIMESTAMP | NOT NULL |

## Validation Rules

### Create Ticket
- **customer_name**: 2-255 characters, required
- **phone_number**: 10-20 characters, valid format, required
- **email**: Valid email format, optional
- **department**: One of [Technical Support, Billing, Sales, General], required
- **title**: 5-255 characters, required
- **description**: 10+ characters, required
- **priority**: One of [Low, Medium, High, Urgent], required

### Update Ticket
- All fields are optional
- Same validation rules apply as Create Ticket

## Error Handling

The API returns proper HTTP status codes:

- **200 OK**: Successful GET request
- **201 Created**: Successful POST request
- **400 Bad Request**: Invalid input or request
- **404 Not Found**: Ticket not found
- **422 Unprocessable Entity**: Validation error
- **500 Internal Server Error**: Server error

Error response format:
```json
{
  "detail": "Error message describing what went wrong"
}
```

## Logging

The application logs all important events to:
- **Console**: Real-time logging
- **File**: `logs/app.log`

Log entries include:
- Ticket creation
- Ticket updates
- Ticket deletions
- Authentication events
- Errors and exceptions

## Performance Optimization

1. **Database Indexing**: Indexes on frequently queried columns
2. **Pagination**: Large result sets are paginated (10 items per page default)
3. **Async Operations**: All database operations are async for better performance
4. **Connection Pooling**: Database connections are pooled and reused

## Development Tips

### Adding a New Endpoint

1. Create a route in `app/routes/`
2. Define Pydantic schemas in `app/schemas/`
3. Add business logic in `app/services/`
4. Include the router in `app/main.py`

### Testing Endpoints

Use the Swagger UI at `http://localhost:8000/docs` or curl:

```bash
# Create a ticket
curl -X POST http://localhost:8000/api/tickets \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "John Doe",
    "phone_number": "+1-123-456-7890",
    "email": "john@example.com",
    "department": "Technical Support",
    "title": "Login issue",
    "description": "Cannot login to account",
    "priority": "High"
  }'

# List tickets
curl http://localhost:8000/api/tickets?status=Open

# Get specific ticket
curl http://localhost:8000/api/tickets/1

# Update ticket
curl -X PUT http://localhost:8000/api/tickets/1 \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated title"}'

# Update status
curl -X PATCH http://localhost:8000/api/tickets/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "In Progress"}'
```

## Troubleshooting

### Port Already in Use
```bash
# Kill process using port 8000
lsof -ti:8000 | xargs kill -9
```

### Database Lock Issues
- Delete `ticket_support.db` and restart the application

### CORS Issues
- CORS is enabled for all origins. Modify in `app/main.py` if needed

## Next Steps

1. ✅ Implement authentication system
2. ✅ Add role-based access control
3. ✅ Implement ticket history/audit log
4. ✅ Add SLA tracking
5. ✅ Set up email notifications
6. ✅ Deploy to production
7. ✅ Add WebSocket for real-time updates

## License

This project is provided as-is for educational purposes.

## Support

For issues or questions, please refer to the PROJECT_PLAN.md file for detailed development guidelines.

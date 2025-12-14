# Ticket Support System - Project Plan

## Overview
A FastAPI-based Ticket Support System for managing customer support tickets in a call center environment.

---

## Project Phases

### Phase 1: Project Setup & Infrastructure
- Initialize FastAPI project structure
- Set up database (SQLite for development, PostgreSQL for production)
- Configure environment variables
- Set up virtual environment and dependencies
- Create database models with SQLAlchemy

### Phase 2: Backend Development
- Implement Pydantic models for validation
- Create database schema and migrations
- Build RESTful API endpoints
- Implement authentication (JWT)
- Add input validation and error handling
- Set up logging system

### Phase 3: Frontend Development
- Create HTML/CSS/JavaScript structure
- Build Dashboard page (view all tickets)
- Build Add Ticket page (create new ticket)
- Build Edit Ticket page (update ticket details)
- Implement client-side validation
- Add responsive design

### Phase 4: Integration & Testing
- Connect frontend to backend API
- Test all endpoints
- Implement error handling in UI
- Test data flow and persistence
- Performance testing

### Phase 5: Enhancements & Deployment
- Add advanced filtering and search
- Implement ticket history/audit log
- Add SLA tracking
- Deploy to production
- Monitor and maintain

---

## Detailed To-Do List

### ✅ Phase 1: Project Setup & Infrastructure

#### 1.1 Project Initialization
- [ ] Create project directory structure
- [ ] Initialize git repository
- [ ] Create Python virtual environment
- [ ] Create requirements.txt with dependencies
- [ ] Create .env.example file
- [ ] Create .gitignore file

#### 1.2 Database Setup
- [ ] Install and configure SQLAlchemy
- [ ] Create database connection
- [ ] Create Ticket data model (SQLAlchemy ORM)
- [ ] Create User data model (for agents/admins)
- [ ] Set up database initialization script
- [ ] Create indexes on ticket_id, phone_number, status

#### 1.3 Configuration
- [ ] Create config.py for environment variables
- [ ] Set up database configuration
- [ ] Configure CORS settings
- [ ] Set up logging configuration

---

### ✅ Phase 2: Backend Development

#### 2.1 Pydantic Models & Validation
- [ ] Create TicketCreate schema
- [ ] Create TicketUpdate schema
- [ ] Create TicketResponse schema
- [ ] Create UserCreate schema
- [ ] Create UserResponse schema
- [ ] Add field validation (email, phone_number, priority)

#### 2.2 Database Models
- [ ] Create Ticket table with all fields
- [ ] Create User table (agents/admins)
- [ ] Add relationships between models
- [ ] Create database migrations

#### 2.3 API Endpoints - Tickets
- [ ] POST /api/tickets → Create ticket
- [ ] GET /api/tickets → List all tickets (with pagination)
- [ ] GET /api/tickets/{ticket_id} → Get ticket details
- [ ] PUT /api/tickets/{ticket_id} → Update ticket
- [ ] PATCH /api/tickets/{ticket_id}/status → Update status
- [ ] DELETE /api/tickets/{ticket_id} → Close/delete ticket
- [ ] GET /api/tickets/search → Search by phone or title

#### 2.4 API Endpoints - Users (Authentication)
- [ ] POST /api/auth/register → Register user
- [ ] POST /api/auth/login → Login user
- [ ] POST /api/auth/logout → Logout user
- [ ] GET /api/auth/me → Get current user

#### 2.5 Business Logic
- [ ] Implement ticket creation logic
- [ ] Implement status update logic
- [ ] Implement search/filter logic
- [ ] Add validation for status transitions
- [ ] Track updated_at timestamps

#### 2.6 Error Handling & Logging
- [ ] Create custom exception handlers
- [ ] Add try-catch blocks to endpoints
- [ ] Implement logging system
- [ ] Add request/response logging
- [ ] Create error response models

---

### ✅ Phase 3: Frontend Development

#### 3.1 Project Structure
- [ ] Create frontend directory structure
- [ ] Create static folder for CSS/JS
- [ ] Create templates folder for HTML
- [ ] Set up static file serving in FastAPI

#### 3.2 Dashboard Page
- [ ] Create base.html (layout template)
- [ ] Create dashboard.html
- [ ] Implement ticket table with columns:
  - ticket_id, title, customer_name, status, department, priority, created_at
- [ ] Add sorting functionality
- [ ] Add pagination controls
- [ ] Add status badges (color-coded)
- [ ] Add filter buttons (by status, department, priority)
- [ ] Add search bar (phone number, ticket ID)
- [ ] Add "Create New Ticket" button
- [ ] Add "Edit" and "View" action buttons
- [ ] Create dashboard.js for API calls

#### 3.3 Add Ticket Page
- [ ] Create add_ticket.html
- [ ] Create form with fields:
  - title, customer_name, phone_number, email, department, description, priority
- [ ] Add client-side validation
- [ ] Add form submission handler
- [ ] Display success/error messages
- [ ] Redirect to dashboard after creation
- [ ] Create add_ticket.js for API calls

#### 3.4 Edit Ticket Page
- [ ] Create edit_ticket.html
- [ ] Load ticket data by ID
- [ ] Create form with fields:
  - title, description, status, assigned_agent, priority
- [ ] Add update submission handler
- [ ] Add status update functionality
- [ ] Display success/error messages
- [ ] Add delete button (soft delete/close)
- [ ] Create edit_ticket.js for API calls

#### 3.5 Styling & UI/UX
- [ ] Create main.css with styling
- [ ] Add responsive design (mobile-friendly)
- [ ] Create color scheme for statuses
- [ ] Add icons for actions
- [ ] Implement loading spinners
- [ ] Create toast/notification system

---

### ✅ Phase 4: Integration & Testing

#### 4.1 API Integration
- [ ] Test all endpoints with Postman/curl
- [ ] Verify CRUD operations
- [ ] Test pagination and filtering
- [ ] Test search functionality
- [ ] Verify error responses

#### 4.2 Frontend Integration
- [ ] Connect dashboard to GET /api/tickets
- [ ] Connect add ticket form to POST /api/tickets
- [ ] Connect edit form to PUT /api/tickets/{ticket_id}
- [ ] Connect status update to PATCH /api/tickets/{ticket_id}/status
- [ ] Verify form data submission
- [ ] Test success/error handling

#### 4.3 Testing
- [ ] Unit tests for models
- [ ] Unit tests for routes
- [ ] Integration tests
- [ ] Frontend functional tests
- [ ] Test error scenarios

---

### ✅ Phase 5: Enhancements & Deployment

#### 5.1 Advanced Features
- [ ] Implement ticket history/audit log
- [ ] Add SLA tracking
- [ ] Implement real-time updates (WebSocket)
- [ ] Add export to CSV functionality
- [ ] Add advanced search filters

#### 5.2 Performance Optimization
- [ ] Add database indexes
- [ ] Implement caching
- [ ] Optimize query performance
- [ ] Load testing

#### 5.3 Security
- [ ] Implement JWT authentication
- [ ] Add role-based access control (RBAC)
- [ ] Add input sanitization
- [ ] Implement rate limiting
- [ ] Add HTTPS support

#### 5.4 Deployment
- [ ] Create Docker configuration
- [ ] Set up CI/CD pipeline
- [ ] Configure production database
- [ ] Set up monitoring and alerting
- [ ] Deploy to production server

---

## Tech Stack

### Backend
- **Framework**: FastAPI
- **ORM**: SQLAlchemy (async)
- **Database**: SQLite (dev), PostgreSQL (prod)
- **Validation**: Pydantic
- **Authentication**: JWT (PyJWT)
- **HTTP Client**: httpx/requests

### Frontend
- **HTML5/CSS3/JavaScript (Vanilla)**
- **Responsive Design**: CSS Grid/Flexbox
- **API Communication**: Fetch API

### Tools
- **Package Manager**: pip
- **Virtual Environment**: venv
- **Database Manager**: Alembic (migrations)

---

## Database Schema

### Tickets Table
```
ticket_id: INT (PRIMARY KEY, AUTO-INCREMENT)
title: VARCHAR(255)
department: VARCHAR(50)
description: TEXT
status: VARCHAR(20) - Open, In Progress, Resolved, Closed
customer_name: VARCHAR(255)
phone_number: VARCHAR(20)
email: VARCHAR(255) - NULLABLE
priority: VARCHAR(20) - Low, Medium, High, Urgent
assigned_agent: INT (FOREIGN KEY) - NULLABLE
created_at: TIMESTAMP
updated_at: TIMESTAMP
```

### Users Table
```
id: INT (PRIMARY KEY, AUTO-INCREMENT)
username: VARCHAR(255) (UNIQUE)
email: VARCHAR(255) (UNIQUE)
password_hash: VARCHAR(255)
role: VARCHAR(50) - Agent, Supervisor, Admin
created_at: TIMESTAMP
```

---

## API Endpoints Summary

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | /api/tickets | Create new ticket | Required |
| GET | /api/tickets | List tickets (paginated) | Required |
| GET | /api/tickets/{id} | Get ticket details | Required |
| PUT | /api/tickets/{id} | Update ticket | Required |
| PATCH | /api/tickets/{id}/status | Update status | Required |
| DELETE | /api/tickets/{id} | Delete ticket | Required |
| GET | /api/tickets/search | Search tickets | Required |
| POST | /api/auth/register | Register user | No |
| POST | /api/auth/login | Login user | No |
| GET | / | Dashboard page | Required |
| GET | /add-ticket | Add ticket page | Required |
| GET | /edit-ticket/{id} | Edit ticket page | Required |

---

## File Structure

```
ticket-support-system/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app entry point
│   ├── config.py               # Configuration settings
│   ├── database.py             # Database connection
│   ├── models/
│   │   ├── __init__.py
│   │   ├── ticket.py          # Ticket SQLAlchemy model
│   │   └── user.py            # User SQLAlchemy model
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── ticket.py          # Ticket Pydantic schemas
│   │   └── user.py            # User Pydantic schemas
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── tickets.py         # Ticket endpoints
│   │   ├── auth.py            # Auth endpoints
│   │   └── pages.py           # Page routes (HTML)
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ticket_service.py  # Business logic
│   │   └── auth_service.py    # Auth logic
│   └── utils/
│       ├── __init__.py
│       ├── logger.py          # Logging setup
│       └── exceptions.py      # Custom exceptions
├── static/
│   ├── css/
│   │   └── main.css           # Main styles
│   └── js/
│       ├── dashboard.js       # Dashboard logic
│       ├── add_ticket.js      # Add ticket logic
│       └── edit_ticket.js     # Edit ticket logic
├── templates/
│   ├── base.html              # Base template
│   ├── dashboard.html         # Dashboard page
│   ├── add_ticket.html        # Add ticket form
│   └── edit_ticket.html       # Edit ticket form
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── PROJECT_PLAN.md            # This file
```

---

## Dependencies

```
fastapi==0.104.1
uvicorn==0.24.0
sqlalchemy==2.0.23
pydantic==2.5.0
pydantic-settings==2.1.0
python-dotenv==1.0.0
psycopg2-binary==2.9.9
alembic==1.13.0
PyJWT==2.8.1
passlib==1.7.4
python-multipart==0.0.6
aiosqlite==0.19.0
```

---

## Key Implementation Notes

1. **Async Database**: Use SQLAlchemy async for non-blocking database operations
2. **Pagination**: Implement offset/limit pagination on GET /api/tickets
3. **Error Handling**: Return proper HTTP status codes and error messages
4. **Validation**: Use Pydantic for strict input validation
5. **Timestamps**: Auto-set created_at and auto-update updated_at
6. **Status Workflow**: Enforce valid status transitions (Open → In Progress → Resolved → Closed)
7. **Search**: Index phone_number and status for faster queries
8. **Frontend**: Use vanilla JavaScript to avoid heavy dependencies
9. **CORS**: Enable CORS for frontend-backend communication
10. **Logging**: Log all ticket operations for audit trail

---

## Success Criteria

✅ All CRUD operations work smoothly
✅ Dashboard displays all tickets with filtering
✅ Add Ticket form validates and creates tickets
✅ Edit Ticket form updates existing tickets
✅ API responses follow REST conventions
✅ Error handling is comprehensive
✅ UI is responsive and user-friendly
✅ Search and filtering work correctly
✅ Data persistence works reliably
✅ System is scalable and maintainable

---

## Next Steps

1. Start with Phase 1: Project Setup
2. Follow the to-do list sequentially
3. Test after each major component
4. Document any changes or deviations
5. Review and refactor before moving to next phase

# Ticket Creation API Requirements

## Backend API Endpoint
- **URL**: `http://localhost:8000/api/tickets`
- **Method**: `POST`
- **Authentication**: Bearer Token (API_KEY from .env.local)

## Required Fields for Ticket Creation

### TicketCreate Model (Required Fields)
```json
{
  "title": "string",           // REQUIRED - Title of the ticket
  "description": "string"      // REQUIRED - Detailed description
}
```

### Optional Fields
```json
{
  "priority": "low|medium|high|urgent",  // Optional, defaults to "medium"
  "job_number": "string",               // Optional - Employee job number
  "name": "string",                      // Optional - Employee name
  "department": "string"                 // Optional - Department (HR, Billing, Technical Support)
}
```

## Current Implementation in agent.py

The agents currently send:
```python
ticket_data = {
    "department": "HR|Billing|Technical Support",  # Department name
    "employee_name": "string",                      # Employee full name
    "employee_email": "string",                     # Employee email
    "issue_description": "string",                  # Issue description
    "status": "open"                                # Ticket status
}
```

## Backend Expected Response (TicketResponse)
```json
{
  "id": "uuid",                    // Ticket ID
  "title": "string",
  "description": "string",
  "priority": "medium",
  "job_number": "string|null",
  "name": "string|null",
  "department": "string|null",
  "status": "open|in_progress|resolved|closed",
  "created_by_id": "uuid",
  "assigned_to_id": "uuid|null",
  "created_at": "datetime",
  "updated_at": "datetime|null",
  "is_deleted": boolean
}
```

## Request Headers Required
```
Authorization: Bearer sk_sBcRBWqceIEe7Zb98oYSi38J0mkRH5WjrUga5pGTy5o
Content-Type: application/json
```

## Ticket Statuses Available
- `open` - Newly created ticket
- `in_progress` - Being worked on
- `resolved` - Issue resolved
- `closed` - Ticket closed

## Priority Levels
- `low` - Low priority
- `medium` - Medium priority (default)
- `high` - High priority
- `urgent` - Urgent/Critical

## API Documentation
Live API docs available at: http://localhost:8000/docs

## Mapping from Agent Payload to Backend

| Agent Field | Backend Field | Type |
|------------|--------------|------|
| department | department | string |
| employee_name | name | string |
| employee_email | (custom field) | string |
| issue_description | description | string |
| (auto-generated) | title | string |
| (auto-generated) | priority | enum |

## Notes
- The current agent implementation sends `employee_email` which is not a standard backend field
- The backend requires `title` and `description` as mandatory fields
- The backend generates `id`, `created_by_id`, `created_at`, `updated_at` automatically
- API Key is: `sk_sBcRBWqceIEe7Zb98oYSi38J0mkRH5WjrUga5pGTy5o`
- Base URL is: `http://localhost:8000/api`

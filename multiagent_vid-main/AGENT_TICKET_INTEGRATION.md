# Agent Ticket Creation Integration

## Overview
The agents have been updated to properly create tickets using the backend API following the `ticket_api_client.py` specification.

## Key Changes

### 1. Updated `create_ticket()` Helper Function
**Location**: agent.py (lines 20-80)

**Required Parameters**:
- `department`: "HR", "Billing", or "Technical Support"
- `employee_name`: Full name of the employee
- `job_number`: Employee job number
- `issue_description`: Detailed description of the issue
- `priority`: "low", "medium", "high", or "urgent" (defaults to "medium")

**API Payload Structure**:
```python
{
    "title": f"{department} - Support Request",
    "description": issue_description,
    "priority": priority,  # Validated against [low, medium, high, urgent]
    "job_number": job_number,
    "name": employee_name,
    "department": department
}
```

**Authentication**:
- Uses X-API-Key header (from `API_KEY` environment variable)
- Endpoint: `POST /api/tickets`

### 2. Updated Department Agents

#### HRAgent (Alex)
- **Collects from user**:
  1. Full name
  2. Employee job number (NEW)
  3. Detailed description
  4. Priority level (NEW - optional, defaults to medium)

- **Function Tool**: `create_hr_ticket(employee_name, job_number, issue_description, priority="medium")`

#### BillingAgent (Sarah)
- **Collects from user**:
  1. Full name
  2. Employee job number (NEW)
  3. Detailed description
  4. Priority level (NEW - optional, defaults to medium)

- **Function Tool**: `create_billing_ticket(employee_name, job_number, issue_description, priority="medium")`

#### TechnicalSupportAgent (Mike)
- **Collects from user**:
  1. Full name
  2. Employee job number (NEW)
  3. Detailed description
  4. Priority level (NEW - optional, defaults to medium)

- **Function Tool**: `create_technical_ticket(employee_name, job_number, issue_description, priority="medium")`

## Field Mapping

| Agent Collects | API Field | Type | Required |
|---|---|---|---|
| Full Name | `name` | string | ✅ Yes |
| Job Number | `job_number` | string | ✅ Yes |
| Description | `description` | string | ✅ Yes |
| Priority | `priority` | enum | ✅ Yes |
| Department | `department` | string | ✅ Yes |
| (Auto-generated) | `title` | string | ✅ Yes |

## Priority Levels
Valid values: `low`, `medium`, `high`, `urgent`
- Invalid values are normalized to `medium`
- User input is case-insensitive

## Response Handling
The agents handle both response formats:
- `id` field (standard)
- `ticket_id` field (if provided by backend)

Returns the ticket ID to the user after successful creation.

## Error Handling
- Validates priority against allowed values
- Handles API connection errors gracefully
- Returns user-friendly error messages
- Provides ticket ID in success response

## Example Flow

### User calls HRAgent:
```
User: "Hi, I need help with a leave request"
Alex: "Great! I'm Alex from HR. I'll help you create a ticket. What's your full name?"
User: "John Smith"
Alex: "Thank you, John. What's your employee job number?"
User: "EMP12345"
Alex: "Got it. Can you describe your leave request in detail?"
User: "I need 5 days leave for vacation from Jan 20-24"
Alex: "And what's the priority level - low, medium, high, or urgent?"
User: "Medium is fine"
Alex: [Creates ticket with all information]
Alex: "Your HR ticket has been created successfully! Your ticket ID is 550e8400-e29b-41d4-a716-446655440000"
```

## Backend Integration Points

**Endpoint**: `POST http://localhost:8000/api/tickets`

**Headers**:
```
X-API-Key: sk_sBcRBWqceIEe7Zb98oYSi38J0mkRH5WjrUga5pGTy5o
Content-Type: application/json
Accept: application/json
```

**Request Validation**:
- Checks all required fields are present
- Validates priority value
- Creates title automatically from department

**Response Fields**:
- `id`: Ticket UUID
- `ticket_id`: Same as id (if returned)
- `status`: Ticket status (defaults to "open")
- `created_at`: Creation timestamp
- Other metadata (priority, department, etc.)

# Ticket Agent - HR Support System API Credentials

## API Connection Configuration

### 1. **API Base URL**
```
http://localhost:8000
```
- **For local development**: `http://localhost:8000`
- **For production (aqlaan.com)**: `https://tickets.aqlaan.com` or `https://api.aqlaan.com`

### 2. **Authentication Method**
The HR Support System uses **JWT (JSON Web Token)** authentication.

**Two-step process:**
1. First, login with credentials to get an access token
2. Use the token to create tickets

### 3. **Default HR Admin Credentials**

| Field | Value |
|-------|-------|
| **Username** | admin |
| **Password** | admin123 |
| **Role** | hr_admin |

---

## Step 1: Get Access Token (Authentication)

### Request
```http
POST /api/auth/login
Content-Type: application/x-www-form-urlencoded

username=admin&password=admin123
```

### Using cURL
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"
```

### Using Python (requests)
```python
import requests

url = "http://localhost:8000/api/auth/login"
data = {
    "username": "admin",
    "password": "admin123"
}

response = requests.post(url, data=data)
token_response = response.json()
access_token = token_response["access_token"]
print(f"Access Token: {access_token}")
```

### Response
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

---

## Step 2: Create a Ticket

### Request Headers
```http
Authorization: Bearer {access_token}
Content-Type: application/json
```

### Endpoint
```http
POST /api/tickets
```

### Request Body
```json
{
  "title": "Issue with payroll system",
  "description": "I cannot access my payroll details. The system shows an error.",
  "priority": "high",
  "job_number": "EMP001",
  "name": "John Doe",
  "department": "Finance"
}
```

### Using cURL
```bash
curl -X POST "http://localhost:8000/api/tickets" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Issue with payroll system",
    "description": "I cannot access my payroll details.",
    "priority": "high",
    "job_number": "EMP001",
    "name": "John Doe",
    "department": "Finance"
  }'
```

### Using Python
```python
import requests
import json

# Step 1: Get token
auth_url = "http://localhost:8000/api/auth/login"
auth_data = {"username": "admin", "password": "admin123"}
auth_response = requests.post(auth_url, data=auth_data)
token = auth_response.json()["access_token"]

# Step 2: Create ticket
ticket_url = "http://localhost:8000/api/tickets"
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}
ticket_data = {
    "title": "Issue with payroll system",
    "description": "I cannot access my payroll details.",
    "priority": "high",
    "job_number": "EMP001",
    "name": "John Doe",
    "department": "Finance"
}

response = requests.post(ticket_url, headers=headers, json=ticket_data)
print(response.json())
```

### Response
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Issue with payroll system",
  "description": "I cannot access my payroll details.",
  "status": "open",
  "priority": "high",
  "job_number": "EMP001",
  "name": "John Doe",
  "department": "Finance",
  "created_by_id": "...",
  "assigned_to_id": null,
  "created_at": "2025-12-27T10:30:00",
  "updated_at": null,
  "is_deleted": false
}
```

---

## Ticket Fields Reference

### Required Fields
| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `title` | string | Brief summary of the issue | "Cannot access payroll" |
| `description` | string | Detailed explanation | "System shows error 500..." |

### Optional Fields
| Field | Type | Default | Options |
|-------|------|---------|---------|
| `priority` | string | "medium" | "low", "medium", "high", "urgent" |
| `job_number` | string | null | Employee ID |
| `name` | string | null | Employee name |
| `department` | string | null | Department name |

---

## Environment Variables for Ticket Agent

Update your `.env` file in the Ticket Agent directory:

```env
# HR Support System API Configuration
API_BASE_URL=http://localhost:8000
API_USERNAME=admin
API_PASSWORD=admin123

# Optional: Pre-generated token (if token caching needed)
API_TOKEN=

# Other Agent Settings
OPENAI_API_KEY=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
LIVEKIT_URL=wss://ticket-fi1ufrxe.livekit.cloud
LIVEKIT_API_KEY=API2SfKpV9riRdQ
LIVEKIT_API_SECRET=qa3BfvsHw7gRBbtirSNksxl824TB6BL2yiZbXvkkaMQ
```

---

## Implementation in Ticket Agent

### Example: Update ticket_api_client.py

```python
from config.settings import get_settings

class TicketAPIClient:
    def __init__(self):
        self.settings = get_settings()
        self.base_url = self.settings.api.base_url
        self.username = os.getenv("API_USERNAME", "admin")
        self.password = os.getenv("API_PASSWORD", "admin123")
        self._token = None
        self._token_expires = None
    
    def _get_token(self):
        """Get or refresh JWT token"""
        if self._token and self._token_expires > datetime.now():
            return self._token
        
        url = f"{self.base_url}/api/auth/login"
        data = {"username": self.username, "password": self.password}
        response = requests.post(url, data=data)
        response.raise_for_status()
        
        token_data = response.json()
        self._token = token_data["access_token"]
        self._token_expires = datetime.now() + timedelta(minutes=25)
        return self._token
    
    def create_ticket(self, ticket_data: dict):
        """Create a new ticket"""
        token = self._get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        url = f"{self.base_url}/api/tickets"
        response = requests.post(url, headers=headers, json=ticket_data)
        response.raise_for_status()
        return response.json()
```

---

## API Endpoints Summary

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|----------------|
| POST | `/api/auth/login` | Get access token | ❌ No |
| POST | `/api/tickets` | Create ticket | ✅ Yes |
| GET | `/api/tickets` | List tickets | ✅ Yes |
| GET | `/api/tickets/{id}` | Get ticket details | ✅ Yes |
| PUT | `/api/tickets/{id}` | Update ticket | ✅ Yes |
| DELETE | `/api/tickets/{id}` | Delete ticket | ✅ Yes |

---

## Troubleshooting

### Error: "Incorrect username or password"
- Verify credentials are correct: `admin` / `admin123`
- Check that the API server is running on port 8000

### Error: "Invalid authorization header"
- Ensure token is prefixed with "Bearer "
- Check token hasn't expired (expires in 30 minutes)
- Request a new token

### Error: "Employee not found"
- Ensure the employee record exists in the system
- Job number must match exactly
- Create employee record first if needed

### Connection refused
- Verify API server is running: `ps aux | grep uvicorn`
- Check API_BASE_URL configuration
- For production, use: `https://tickets.aqlaan.com`

---

## Testing the Connection

### Quick Test Script
```bash
#!/bin/bash

# Variables
API_URL="http://localhost:8000"
USERNAME="admin"
PASSWORD="admin123"

# Step 1: Login
echo "Step 1: Getting access token..."
TOKEN_RESPONSE=$(curl -s -X POST "$API_URL/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=$USERNAME&password=$PASSWORD")

TOKEN=$(echo $TOKEN_RESPONSE | jq -r '.access_token')
echo "Token received: ${TOKEN:0:20}..."

# Step 2: Create ticket
echo -e "\nStep 2: Creating ticket..."
TICKET_RESPONSE=$(curl -s -X POST "$API_URL/api/tickets" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Ticket from Agent",
    "description": "This is a test ticket created by the agent.",
    "priority": "medium",
    "job_number": "TEST001",
    "name": "Test User",
    "department": "Support"
  }')

echo "Ticket created:"
echo $TICKET_RESPONSE | jq '.'
```

Save as `test_api.sh` and run:
```bash
chmod +x test_api.sh
./test_api.sh
```

---

## Production Credentials

When deploying to production (aqlaan.com):

1. **Change admin password** in the HR system
2. **Create API service account** (separate credentials for agent)
3. **Update API_BASE_URL** to: `https://tickets.aqlaan.com`
4. **Store credentials securely** in environment variables
5. **Enable HTTPS** for all API calls
6. **Implement rate limiting** on API keys

# HR Support System - API Key Implementation Guide

## 📋 Overview
The system now supports API key authentication for agent-to-backend communication. Agents can create tickets without needing to login with username/password.

---

## 🔐 API Key Management (Admin Only)

### **1. Create API Key**
```http
POST /api/api-keys/
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "name": "Ticket Agent",
  "description": "API key for automated ticket creation from agent",
  "expires_in_days": 365
}
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Ticket Agent",
  "description": "API key for automated ticket creation from agent",
  "key": "sk_X7j9kL2mN4pQ6rS8tU0vW1xYz2aB3cD4",
  "is_active": true,
  "created_at": "2025-12-27T13:00:00",
  "expires_at": "2026-12-27T13:00:00"
}
```

**Important:** Save the `key` value - it's only shown once on creation!

---

### **2. List API Keys**
```http
GET /api/api-keys/
Authorization: Bearer <admin_token>
```

**Response:**
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Ticket Agent",
    "description": "API key for automated ticket creation from agent",
    "is_active": true,
    "created_at": "2025-12-27T13:00:00",
    "last_used_at": "2025-12-27T13:15:30",
    "expires_at": "2026-12-27T13:00:00"
  }
]
```

### **3. Toggle API Key (Enable/Disable)**
```http
POST /api/api-keys/{key_id}/toggle
Authorization: Bearer <admin_token>
```

### **4. Delete API Key**
```http
DELETE /api/api-keys/{key_id}
Authorization: Bearer <admin_token>
```

---

## 🎫 Create Tickets Using API Key

### **Option 1: Using API Key Header**
```bash
curl -X POST "http://localhost:8080/api/tickets/" \
  -H "X-API-Key: sk_X7j9kL2mN4pQ6rS8tU0vW1xYz2aB3cD4" \
  -H "Content-Type: application/json" \
  -d "{
    \"title\": \"Employee needs password reset\",
    \"description\": \"User cannot access payroll system\",
    \"priority\": \"high\",
    \"job_number\": \"EMP001\"
  }"
```

### **Option 2: Using Python**
```python
import requests

API_KEY = "sk_X7j9kL2mN4pQ6rS8tU0vW1xYz2aB3cD4"
BASE_URL = "http://localhost:8080/api"

# Create ticket
response = requests.post(
    f"{BASE_URL}/tickets/",
    headers={"X-API-Key": API_KEY},
    json={
        "title": "Employee needs password reset",
        "description": "User cannot access payroll system",
        "priority": "high",
        "job_number": "EMP001"
    }
)

ticket = response.json()
print(f"Ticket created: {ticket['id']}")
```

### **Option 3: Using Node.js/JavaScript**
```javascript
const apiKey = "sk_X7j9kL2mN4pQ6rS8tU0vW1xYz2aB3cD4";
const baseURL = "http://localhost:8080/api";

async function createTicket(title, description, priority, jobNumber) {
  const response = await fetch(`${baseURL}/tickets/`, {
    method: "POST",
    headers: {
      "X-API-Key": apiKey,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      title,
      description,
      priority,
      job_number: jobNumber
    })
  });

  const ticket = await response.json();
  console.log(`Ticket created: ${ticket.id}`);
  return ticket;
}

// Usage
createTicket(
  "Employee needs password reset",
  "User cannot access payroll system",
  "high",
  "EMP001"
);
```

---

## 📊 Complete Workflow

### **Step 1: Admin Creates API Key**
```bash
# Login as admin
curl -X POST "http://localhost:8080/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin"

# Response: get access_token

# Create API key for agent
curl -X POST "http://localhost:8080/api/api-keys/" \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Ticket Agent\",
    \"description\": \"Agent for automated ticket creation\",
    \"expires_in_days\": 365
  }"

# Response: save the "key" value!
```

### **Step 2: Agent Uses API Key to Create Tickets**
```bash
# Agent creates ticket using the API key
curl -X POST "http://localhost:8080/api/tickets/" \
  -H "X-API-Key: sk_X7j9kL2mN4pQ6rS8tU0vW1xYz2aB3cD4" \
  -H "Content-Type: application/json" \
  -d "{
    \"title\": \"Support ticket from agent\",
    \"description\": \"Auto-created from agent system\",
    \"priority\": \"medium\",
    \"job_number\": \"EMP001\"
  }"

# Response: ticket created successfully!
```

---

## 🔑 API Key Features

| Feature | Details |
|---------|---------|
| **Format** | `sk_` prefix + 43 random alphanumeric characters |
| **Security** | Securely hashed in database |
| **Expiration** | Optional (can be set to never expire) |
| **Tracking** | `last_used_at` timestamp updated on each use |
| **Revocation** | Can be disabled/deleted anytime |
| **User Linked** | Each key is tied to an admin user for audit trail |

---

## ⚠️ Security Best Practices

1. **Never commit API keys** to version control
2. **Rotate keys periodically** for production use
3. **Use environment variables** to store API keys:
   ```bash
   export AGENT_API_KEY="sk_X7j9kL2mN4pQ6rS8tU0vW1xYz2aB3cD4"
   ```
4. **Monitor usage** by checking `last_used_at` timestamp
5. **Revoke immediately** if key is compromised
6. **Set expiration dates** for automatic rotation
7. **Use HTTPS in production** to encrypt API key transmission

---

## 📝 Priority & Job Number Reference

### **Priority Levels:**
- `low` - Low priority
- `medium` - Medium priority
- `high` - High priority
- `urgent` - Urgent priority

### **Job Number:**
- Must exist in the system (for HR/Admin users)
- Associates ticket with specific employee
- If not provided by admin, ticket is assigned to first employee

---

## 🧪 Testing API Key

```bash
# Test if API key is valid
curl -X POST "http://localhost:8080/api/tickets/" \
  -H "X-API-Key: INVALID_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"title\": \"Test\", \"description\": \"Test\", \"priority\": \"low\"}"

# Response: 
# 401 Unauthorized - "Invalid or inactive API key"
```

---

## 📌 Endpoints Summary

| Endpoint | Method | Purpose | Auth |
|----------|--------|---------|------|
| `/api/api-keys/` | POST | Create API key | Admin JWT |
| `/api/api-keys/` | GET | List API keys | Admin JWT |
| `/api/api-keys/{id}` | GET | Get API key details | Admin JWT |
| `/api/api-keys/{id}/toggle` | POST | Enable/disable API key | Admin JWT |
| `/api/api-keys/{id}` | DELETE | Delete API key | Admin JWT |
| `/api/tickets/` | POST | Create ticket | JWT or API Key |

---

## 🚀 Example: Agent Integration

```python
# agent.py
import requests
from typing import Optional

class TicketAgent:
    def __init__(self, api_key: str, base_url: str = "http://localhost:8080/api"):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {
            "X-API-Key": api_key,
            "Content-Type": "application/json"
        }
    
    def create_ticket(
        self,
        title: str,
        description: str,
        priority: str = "medium",
        job_number: Optional[str] = None
    ) -> dict:
        """Create a support ticket"""
        payload = {
            "title": title,
            "description": description,
            "priority": priority
        }
        if job_number:
            payload["job_number"] = job_number
        
        response = requests.post(
            f"{self.base_url}/tickets/",
            headers=self.headers,
            json=payload
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to create ticket: {response.text}")

# Usage
agent = TicketAgent("sk_X7j9kL2mN4pQ6rS8tU0vW1xYz2aB3cD4")
ticket = agent.create_ticket(
    title="System error on employee portal",
    description="Employee cannot login to the HR system",
    priority="high",
    job_number="EMP001"
)
print(f"Created ticket {ticket['id']}")
```

---

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| **401 Invalid API Key** | Check if key is correct and active |
| **401 API Key Expired** | Create a new API key with longer expiration |
| **400 Employee Not Found** | Verify job_number exists in system |
| **401 User Not Active** | Check if admin who created key is still active |

---

## ✅ Next Steps

1. Create API key using admin login
2. Share key securely with agent team
3. Implement error handling in agent code
4. Monitor key usage via `last_used_at` timestamp
5. Rotate keys every 6-12 months

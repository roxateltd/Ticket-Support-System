# 🔑 API Key Quick Reference

## Create API Key (Admin Only)

```bash
# 1. Login as admin
TOKEN=$(curl -s -X POST "http://localhost:8080/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin" | jq -r '.access_token')

# 2. Create API key
curl -X POST "http://localhost:8080/api/api-keys/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Ticket Agent",
    "description": "Agent for creating tickets",
    "expires_in_days": 365
  }' | jq '.key'

# Output: sk_XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
# 👈 SAVE THIS KEY!
```

---

## Create Tickets with API Key

### **Using cURL**
```bash
curl -X POST "http://localhost:8080/api/tickets/" \
  -H "X-API-Key: sk_XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Issue Title",
    "description": "Issue Description",
    "priority": "high",
    "job_number": "EMP001"
  }'
```

### **Using Python**
```python
import requests

API_KEY = "sk_XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX"

response = requests.post(
    "http://localhost:8080/api/tickets/",
    headers={"X-API-Key": API_KEY},
    json={
        "title": "Issue Title",
        "description": "Issue Description",
        "priority": "high",
        "job_number": "EMP001"
    }
)

print(response.json())
```

### **Using JavaScript**
```javascript
const API_KEY = "sk_XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX";

fetch("http://localhost:8080/api/tickets/", {
  method: "POST",
  headers: {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json"
  },
  body: JSON.stringify({
    title: "Issue Title",
    description: "Issue Description",
    priority: "high",
    job_number: "EMP001"
  })
})
.then(r => r.json())
.then(ticket => console.log(`Created: ${ticket.id}`));
```

---

## API Key Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/api-keys/` | POST | Create API key |
| `/api/api-keys/` | GET | List API keys |
| `/api/api-keys/{id}` | GET | Get key details |
| `/api/api-keys/{id}/toggle` | POST | Enable/disable key |
| `/api/api-keys/{id}` | DELETE | Delete API key |
| `/api/tickets/` | POST | Create ticket (with API key) |

---

## Ticket Priorities
- `low`
- `medium`
- `high`
- `urgent`

---

## Authentication Methods

### **Option 1: API Key (For Agents)**
```bash
-H "X-API-Key: sk_XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX"
```

### **Option 2: JWT Token (For Users)**
```bash
-H "Authorization: Bearer <token>"
```

---

## Response Examples

### **Success (201)**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Issue Title",
  "description": "Issue Description",
  "priority": "high",
  "status": "open",
  "job_number": "EMP001",
  "name": "John Doe",
  "department": "IT",
  "created_at": "2025-12-27T13:00:00"
}
```

### **Error: Invalid API Key (401)**
```json
{
  "detail": "Invalid or inactive API key"
}
```

### **Error: Employee Not Found (400)**
```json
{
  "detail": "Employee with job number 'EMP999' not found"
}
```

---

## Security Checklist

- ✅ API keys are hashed in database
- ✅ Keys can expire automatically
- ✅ Usage is tracked (last_used_at)
- ✅ Keys can be revoked instantly
- ✅ Each key is linked to admin user (audit trail)
- ✅ Support HTTPS in production
- ✅ Store key in environment variables
- ⚠️ Never commit key to version control
- ⚠️ Rotate keys periodically

---

## Common Issues

**"Invalid or inactive API key"**
- Check if key is spelled correctly
- Check if key is still active (`/api/api-keys/` to list)
- Check if key has expired

**"Employee with job number 'X' not found"**
- Verify employee exists in system
- Check correct job number

**"User not found or inactive"**
- Check if admin who created key is still active

---

## Key Format

```
sk_XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
   ↑
   Prefix: "sk_" (Secure Key)
   
   Followed by 43 random base64url characters
```

---

See [API_KEY_GUIDE.md](API_KEY_GUIDE.md) for detailed documentation.

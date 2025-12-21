# API Key Quick Reference

## Quick Start (2 minutes)

### 1. Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```
Save the `access_token` from the response.

### 2. Generate API Key
```bash
curl -X POST http://localhost:8000/api/auth/api-key/generate \
  -H "Authorization: Bearer {access_token}"
```
Save the returned `api_key` securely.

### 3. Use API Key to Login
```bash
curl -X POST http://localhost:8000/api/auth/login-with-api-key \
  -H "X-API-Key: {api_key}"
```
This returns a new JWT token you can use for API requests.

---

## API Endpoints Summary

| Method | Endpoint | Purpose | Header |
|--------|----------|---------|--------|
| POST | `/api/auth/login` | Login with username/password | Content-Type: application/json |
| POST | `/api/auth/register` | Create new user | Content-Type: application/json |
| POST | `/api/auth/api-key/generate` | Generate API key | Authorization: Bearer {token} |
| GET | `/api/auth/api-key/status` | Check if API key exists | Authorization: Bearer {token} |
| POST | `/api/auth/login-with-api-key` | Login using API key | X-API-Key: {api_key} |
| POST | `/api/auth/api-key/revoke` | Revoke API key | Authorization: Bearer {token} |

---

## Common Use Cases

### Use Case 1: Third-Party Integration
You want a service to access your tickets without storing a password.

```bash
# Step 1: Get JWT token with API key
curl -X POST http://localhost:8000/api/auth/login-with-api-key \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json"

# Step 2: Use JWT in subsequent requests
curl http://localhost:8000/api/tickets \
  -H "Authorization: Bearer {jwt_token}"
```

### Use Case 2: Automated Scripts
Your CI/CD pipeline needs to create tickets.

```bash
#!/bin/bash

# Environment variables (set in CI/CD)
API_KEY=$TICKET_API_KEY
API_URL="http://localhost:8000"

# Login
RESPONSE=$(curl -s -X POST $API_URL/api/auth/login-with-api-key \
  -H "X-API-Key: $API_KEY")

TOKEN=$(echo $RESPONSE | jq -r '.access_token')

# Create ticket
curl -X POST $API_URL/api/tickets \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Automated Ticket",
    "description": "Created by CI/CD",
    "department": "IT",
    "priority": "High"
  }'
```

### Use Case 3: Mobile App
Your mobile app needs persistent login without passwords.

```javascript
const API_KEY = localStorage.getItem('api_key');

async function getTickets() {
  // Get token
  const response = await fetch('/api/auth/login-with-api-key', {
    method: 'POST',
    headers: { 'X-API-Key': API_KEY }
  });
  
  const { access_token } = await response.json();
  
  // Fetch tickets
  const tickets = await fetch('/api/tickets', {
    headers: { 'Authorization': `Bearer ${access_token}` }
  });
  
  return tickets.json();
}
```

---

## Security Tips

✓ **Generate keys in secure environments** - Only create keys when you need them  
✓ **Rotate regularly** - Revoke and regenerate keys periodically (monthly/quarterly)  
✓ **Store securely** - Use `.env` files, not hardcoded values  
✓ **Revoke when done** - If a service no longer needs access, revoke its key  
✓ **Use HTTPS** - Never send API keys over unencrypted connections  
✓ **Limited scope** - If possible, create keys with restricted permissions  

---

## Troubleshooting

### "Invalid API key"
- Check that you're using the exact key from generation
- Keys are case-sensitive
- Verify the key hasn't been revoked

### "Missing or invalid authorization header"
- Make sure you're using `Authorization: Bearer {token}` format
- Check that there's a space between "Bearer" and the token
- Token must be the JWT from login response

### "Token has expired"
- Tokens last 30 minutes by default
- Generate a new token using your API key
- Check server time synchronization

### Forgot your API key?
- You cannot retrieve old API keys
- Revoke the old one: `POST /api/auth/api-key/revoke`
- Generate a new one: `POST /api/auth/api-key/generate`

---

## Response Examples

### Generate API Key Response
```json
{
  "api_key": "a-PIUnXKnOyVVxb6HXT6ryyiw8Xl8R-8TuIT-Va0ADU",
  "message": "Keep this API key safe and never share it"
}
```

### Login with API Key Response
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "admin",
    "email": "admin@ticketsupport.com",
    "role": "Admin",
    "created_at": "2025-12-14T11:29:15.695623"
  }
}
```

### API Key Status Response
```json
{
  "has_api_key": true,
  "created_at": "2025-12-14T11:29:15.695623"
}
```

### Error Response
```json
{
  "detail": "Invalid API key"
}
```

---

## Environment Variables Example

```bash
# .env file for your application
TICKET_API_BASE_URL=http://localhost:8000
TICKET_API_KEY=a-PIUnXKnOyVVxb6HXT6ryyiw8Xl8R-8TuIT-Va0ADU
```

Then in your code:
```python
import os

api_key = os.getenv('TICKET_API_KEY')
base_url = os.getenv('TICKET_API_BASE_URL')
```

---

## Support

For issues or questions:
1. Check [API_KEY_GUIDE.md](./API_KEY_GUIDE.md) for detailed documentation
2. Review the integration examples for your language
3. Check server logs for authentication errors
4. Verify your API key hasn't been revoked

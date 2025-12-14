# API Key Management

## Overview

The Ticket Support System now supports API key authentication, allowing you to authenticate programmatically without storing passwords in your applications.

## Endpoints

### 1. Generate API Key
**Endpoint:** `POST /api/auth/api-key/generate`

**Required Headers:**
- `Authorization: Bearer {jwt_token}`

**Response:**
```json
{
    "api_key": "a-PIUnXKnOyVVxb6HXT6ryyiw8Xl8R-8TuIT-Va0ADU",
    "message": "Keep this API key safe and never share it"
}
```

**Example:**
```bash
TOKEN="your-jwt-token-here"
curl -X POST http://localhost:8000/api/auth/api-key/generate \
  -H "Authorization: Bearer $TOKEN"
```

⚠️ **Important:** The API key is only shown once during generation. Store it securely. You cannot retrieve it later.

---

### 2. Check API Key Status
**Endpoint:** `GET /api/auth/api-key/status`

**Required Headers:**
- `Authorization: Bearer {jwt_token}`

**Response:**
```json
{
    "has_api_key": true,
    "created_at": "2025-12-14T11:29:15.695623"
}
```

**Example:**
```bash
TOKEN="your-jwt-token-here"
curl -X GET http://localhost:8000/api/auth/api-key/status \
  -H "Authorization: Bearer $TOKEN"
```

---

### 3. Login Using API Key
**Endpoint:** `POST /api/auth/login-with-api-key`

**Required Headers:**
- `X-API-Key: {api_key}`

**Response:**
```json
{
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "user": {
        "username": "admin",
        "email": "admin@ticketsupport.com",
        "role": "Admin",
        "id": 1,
        "created_at": "2025-12-14T11:29:15.695623"
    }
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/auth/login-with-api-key \
  -H "X-API-Key: a-PIUnXKnOyVVxb6HXT6ryyiw8Xl8R-8TuIT-Va0ADU"
```

---

### 4. Revoke API Key
**Endpoint:** `POST /api/auth/api-key/revoke`

**Required Headers:**
- `Authorization: Bearer {jwt_token}`

**Response:**
```json
{
    "message": "API key revoked successfully"
}
```

**Example:**
```bash
TOKEN="your-jwt-token-here"
curl -X POST http://localhost:8000/api/auth/api-key/revoke \
  -H "Authorization: Bearer $TOKEN"
```

---

## Workflow Example

### Step 1: Login with Credentials
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

Response:
```json
{
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "user": { "id": 1, "username": "admin", ... }
}
```

### Step 2: Generate API Key
```bash
curl -X POST http://localhost:8000/api/auth/api-key/generate \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

Response:
```json
{
    "api_key": "a-PIUnXKnOyVVxb6HXT6ryyiw8Xl8R-8TuIT-Va0ADU",
    "message": "Keep this API key safe and never share it"
}
```

### Step 3: Use API Key for Future Logins
```bash
curl -X POST http://localhost:8000/api/auth/login-with-api-key \
  -H "X-API-Key: a-PIUnXKnOyVVxb6HXT6ryyiw8Xl8R-8TuIT-Va0ADU"
```

Response:
```json
{
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "user": { ... }
}
```

---

## Security Best Practices

1. **Never share your API key** - Treat it like a password
2. **Store securely** - Use environment variables or secure vaults
3. **Rotate regularly** - Revoke and regenerate API keys periodically
4. **Use HTTPS** - Always use HTTPS in production to prevent key interception
5. **Scope permissions** - If possible, create keys with limited access

---

## Revoking API Keys

When you revoke an API key:
- The key becomes immediately invalid
- You cannot use it to authenticate anymore
- You can generate a new key at any time

```bash
curl -X POST http://localhost:8000/api/auth/api-key/revoke \
  -H "Authorization: Bearer {your-jwt-token}"
```

---

## Error Responses

### Invalid API Key
```json
{
    "detail": "Invalid API key"
}
```

### Missing Authorization Header
```json
{
    "detail": "Missing or invalid authorization header"
}
```

### Token Expired
```json
{
    "detail": "Token has expired"
}
```

---

## Integration Examples

### Python
```python
import requests

API_KEY = "a-PIUnXKnOyVVxb6HXT6ryyiw8Xl8R-8TuIT-Va0ADU"

# Login with API key
response = requests.post(
    "http://localhost:8000/api/auth/login-with-api-key",
    headers={"X-API-Key": API_KEY}
)

token_data = response.json()
access_token = token_data["access_token"]

# Use JWT token for subsequent requests
headers = {"Authorization": f"Bearer {access_token}"}
tickets = requests.get("http://localhost:8000/api/tickets", headers=headers)
print(tickets.json())
```

### JavaScript
```javascript
const API_KEY = "a-PIUnXKnOyVVxb6HXT6ryyiw8Xl8R-8TuIT-Va0ADU";

// Login with API key
const response = await fetch(
  "http://localhost:8000/api/auth/login-with-api-key",
  {
    method: "POST",
    headers: {
      "X-API-Key": API_KEY,
    },
  }
);

const { access_token } = await response.json();

// Use JWT token for subsequent requests
const ticketsResponse = await fetch(
  "http://localhost:8000/api/tickets",
  {
    headers: {
      Authorization: `Bearer ${access_token}`,
    },
  }
);

const tickets = await ticketsResponse.json();
console.log(tickets);
```

### cURL
```bash
#!/bin/bash

API_KEY="a-PIUnXKnOyVVxb6HXT6ryyiw8Xl8R-8TuIT-Va0ADU"

# Login with API key
TOKEN_RESPONSE=$(curl -s -X POST \
  http://localhost:8000/api/auth/login-with-api-key \
  -H "X-API-Key: $API_KEY")

# Extract token
TOKEN=$(echo $TOKEN_RESPONSE | jq -r '.access_token')

# Use token for API calls
curl -X GET http://localhost:8000/api/tickets \
  -H "Authorization: Bearer $TOKEN"
```

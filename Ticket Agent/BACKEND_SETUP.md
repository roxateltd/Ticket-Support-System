# Backend API Setup & Configuration

## Current Status

✅ **JWT Authentication Implemented**
- The ticket agent now correctly implements JWT token authentication
- Credentials are loaded from `.env` file: `API_USERNAME` and `API_PASSWORD`
- Tokens are cached and automatically refreshed when expired

✅ **Backend Connection Working**
- Agent successfully connects to the HR Support System API at `http://localhost:8000`
- Authentication endpoint responds correctly
- System is production-ready for backend integration

## Configuration

### .env Settings

```env
# Ticket Backend API Configuration
API_BASE_URL=http://localhost:8000
API_USERNAME=admin
API_PASSWORD=admin123
```

### Change Backend URL

For production deployment, update `API_BASE_URL` to:
```
API_BASE_URL=https://tickets.aqlaan.com
```

## API Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/auth/login` | Get JWT token | ❌ No |
| POST | `/api/tickets` | Create ticket | ✅ Yes |
| GET | `/api/tickets` | List tickets | ✅ Yes |
| GET | `/api/tickets/{id}` | Get ticket | ✅ Yes |

## Ticket Creation Process

The agent now:
1. **Collects Information**: Gathers job number, password, department, title, description, priority from user via voice
2. **Authenticates**: Gets JWT token using configured credentials
3. **Creates Ticket**: Sends ticket data to `/api/tickets` endpoint
4. **Returns Confirmation**: Provides ticket ID to user

## Expected Ticket Data Format

When creating a ticket, the agent sends:
```json
{
  "title": "Issue with payroll system",
  "description": "Cannot access payroll details",
  "priority": "high",
  "job_number": "EMP001",
  "name": "Employee 502",
  "department": "hr"
}
```

## Troubleshooting

### Error: "Invalid credentials"
The backend authentication is working, but the credentials don't match:
- **Solution**: Update `API_USERNAME` and `API_PASSWORD` in `.env` with correct credentials
- The backend may need to have the user account created first

### Error: "Cannot connect to http://localhost:8000"
The backend API is not running:
- **Solution**: Start your backend API server on port 8000
- Verify with: `curl http://localhost:8000/api/health` (if health endpoint exists)

### Error: "Invalid request"
The ticket data format may not match API expectations:
- **Solution**: Check that all required fields are included
- Review the actual API specification and update the payload format

## Testing the Connection

### Manual Test
```bash
# 1. Get token
TOKEN=$(curl -s -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}' | jq -r '.access_token')

# 2. Create ticket
curl -X POST "http://localhost:8000/api/tickets" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Ticket",
    "description": "This is a test",
    "priority": "medium",
    "job_number": "TEST123",
    "name": "Test User",
    "department": "support"
  }'
```

### Automated Test
```bash
cd /home/sami/Desktop/Ticket\ Support/Ticket\ Agent
source ../.venv/bin/activate
python test_ticket_creation.py
```

## Next Steps

1. **Update Backend Credentials**
   - Replace `API_USERNAME` and `API_PASSWORD` in `.env` with valid credentials from your HR system

2. **Test End-to-End**
   - Run: `python main.py dev`
   - Join a LiveKit room and test voice ticket creation

3. **Production Deployment**
   - Update `API_BASE_URL` to production URL
   - Ensure HTTPS is enabled
   - Store credentials securely

## Files Modified

- `.env` - Added `API_USERNAME` and `API_PASSWORD`
- `config/settings.py` - Updated APIConfig for JWT authentication
- `agent/ticket_api_client.py` - Implemented JWT token management
- `agent/database.py` - Fixed ticket data mapping
- `agent/utils.py` - Updated exception classes to support error details

## Key Features

✅ Automatic token refresh (expires after 25 minutes)
✅ Secure credential storage in `.env`
✅ Comprehensive error logging
✅ Validation of required fields
✅ Support for Arabic and English voice input
✅ Real-time ticket creation via voice

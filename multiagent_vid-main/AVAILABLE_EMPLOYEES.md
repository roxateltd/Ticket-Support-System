# Available Employees for Agent Testing

## Valid Employee Credentials

The following employees are available in the system and can be used to test the agent verification:

### ✅ Active Employees (Can be used for verification)

#### Employee 1
- **Job Number**: `EMP001`
- **Name**: John Doe
- **Department**: IT
- **Position**: Developer
- **Email**: john.doe@example.com
- **Status**: Active
- **Password**: ❌ Not set (password field is null - cannot verify)

#### Employee 2
- **Job Number**: `EMP002`
- **Name**: Jane Updated (Smith)
- **Department**: HR
- **Position**: Manager
- **Email**: jane.smith@example.com
- **Status**: Active
- **Password**: ❌ Not set (password field is null - cannot verify)

#### Employee 3
- **Job Number**: `EMP004`
- **Name**: Alice Brown
- **Department**: Finance
- **Position**: Accountant
- **Email**: alice.brown@example.com
- **Status**: Active
- **Password**: ❌ Not set (password field is null - cannot verify)

#### Employee 4 ✨ **RECOMMENDED FOR TESTING**
- **Job Number**: `111`
- **Name**: SAMI ARABIAT
- **Department**: Sales
- **Position**: Sales
- **Email**: sami.arabiyat711@gmail.com
- **Phone**: 0771122003
- **Status**: Active ✅
- **Password**: ✅ **PASSWORD SET** (hashed)
- **Hire Date**: 2025-01-01
- **Annual Leave**: 14 days

---

### ❌ Inactive Employees (Cannot use)

#### Employee (Inactive)
- **Job Number**: `777`
- **Name**: SAMI ARABIYAT
- **Department**: Information Technology
- **Position**: AI
- **Status**: Inactive ❌
- **Note**: This employee is inactive and should not be used for verification

---

## Testing Instructions

### Recommended Test Employee
Use this employee to test the agent verification:

**Job Number**: `111`
**Password**: [Need to test actual password or reset]

### Current Issue
- Most employees (EMP001-EMP004) have their password field set to `null`, which means they cannot be verified through the login endpoint
- Only employee with job number `111` has a hashed password stored

### Solution Options

1. **Use Employee 111** (Job Number: `111`)
   - This employee has a password set
   - Can be used for testing if the correct password is known

2. **Create a Test Employee** with a known password
   - Can be done through the backend admin panel
   - Add a new employee with both job number and password

3. **Reset Employee Passwords**
   - Set passwords for existing employees (EMP001-EMP004)
   - Then use them for agent testing

---

## Backend API Details

### Verification Endpoint
- **Endpoint**: `POST /auth/login`
- **Content-Type**: `application/x-www-form-urlencoded`
- **Parameters**:
  - `username`: Job number (e.g., "111")
  - `password`: Employee password

### Example Request
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "X-API-Key: sk_sBcRBWqceIEe7Zb98oYSi38J0mkRH5WjrUga5pGTy5o" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=111&password=YOUR_PASSWORD"
```

### Response (Success)
```json
{
  "access_token": "token_value",
  "token_type": "bearer"
}
```

### Response (Failure)
```json
{
  "detail": "Incorrect username or password"
}
```

---

## Next Steps

1. ✅ Agent code has been updated to use the correct `/auth/login` endpoint
2. ❓ Need to determine the password for employee `111` or create a test employee with known credentials
3. Once password is available, agent verification will work correctly

# Frontend Integration Guide

## Authentication Flow

The HR Support Ticket System uses JWT (JSON Web Tokens) for authentication with role-based access control.

### User Roles

- **admin**: Full system access, can manage users and all data
- **hr**: Human Resources access, can manage employees and tickets
- **employee**: Limited access, can only view/modify own data

### Authentication Steps

#### 1. Login Process

```javascript
// POST /auth/login
const loginData = {
  username: "hr_user",  // or "admin"
  password: "password123"
};

const response = await fetch('/auth/login', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/x-www-form-urlencoded',
  },
  body: new URLSearchParams(loginData)
});

const data = await response.json();
if (response.ok) {
  // Store token securely
  localStorage.setItem('auth_token', data.access_token);
  localStorage.setItem('token_type', data.token_type);
} else {
  // Handle error
  console.error('Login failed:', data.detail);
}
```

#### 2. Making Authenticated Requests

```javascript
// Include token in all authenticated requests
const headers = {
  'Authorization': `Bearer ${localStorage.getItem('auth_token')}`,
  'Content-Type': 'application/json'
};

const response = await fetch('/employees/', {
  method: 'GET',
  headers: headers
});
```

#### 3. Token Refresh

```javascript
// POST /auth/refresh-token
const refreshResponse = await fetch('/auth/refresh-token', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${localStorage.getItem('auth_token')}`
  }
});

if (refreshResponse.ok) {
  const newToken = await refreshResponse.json();
  localStorage.setItem('auth_token', newToken.access_token);
} else {
  // Token expired, redirect to login
  localStorage.removeItem('auth_token');
  window.location.href = '/login';
}
```

#### 4. Logout Process

```javascript
// Clear stored tokens
localStorage.removeItem('auth_token');
localStorage.removeItem('token_type');

// Redirect to login page
window.location.href = '/login';
```

### Error Handling

#### Authentication Errors

```javascript
try {
  const response = await fetch('/protected-endpoint', {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  });

  if (response.status === 401) {
    // Token expired or invalid
    localStorage.removeItem('auth_token');
    window.location.href = '/login';
  } else if (response.status === 403) {
    // Insufficient permissions
    alert('You do not have permission to perform this action');
  } else if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`);
  }

  const data = await response.json();
  return data;
} catch (error) {
  console.error('API request failed:', error);
  throw error;
}
```

## API Integration Patterns

### React Hook Example

```javascript
import { useState, useEffect } from 'react';

function useAPI(endpoint, options = {}) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const token = localStorage.getItem('auth_token');
        const response = await fetch(endpoint, {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
            ...options.headers
          },
          ...options
        });

        if (response.status === 401) {
          localStorage.removeItem('auth_token');
          window.location.href = '/login';
          return;
        }

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const result = await response.json();
        setData(result);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [endpoint]);

  return { data, loading, error };
}

// Usage
function EmployeeList() {
  const { data, loading, error } = useAPI('/employees/');

  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;

  return (
    <div>
      {data.items.map(employee => (
        <div key={employee.id}>
          {employee.first_name} {employee.last_name}
        </div>
      ))}
    </div>
  );
}
```

### Axios Interceptor Example

```javascript
import axios from 'axios';

// Create axios instance
const api = axios.create({
  baseURL: 'http://localhost:8000'
});

// Request interceptor - add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor - handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Usage
const getEmployees = async () => {
  try {
    const response = await api.get('/employees/');
    return response.data;
  } catch (error) {
    console.error('Failed to fetch employees:', error);
    throw error;
  }
};
```

## Data Management

### State Management with Context

```javascript
import React, { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext();

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('auth_token');
    if (token) {
      // Validate token and get user info
      fetch('/auth/me', {
        headers: { 'Authorization': `Bearer ${token}` }
      })
        .then(res => res.json())
        .then(userData => setUser(userData))
        .catch(() => {
          localStorage.removeItem('auth_token');
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const login = async (credentials) => {
    const response = await fetch('/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams(credentials)
    });

    if (response.ok) {
      const data = await response.json();
      localStorage.setItem('auth_token', data.access_token);
      // Get user info
      const userResponse = await fetch('/auth/me', {
        headers: { 'Authorization': `Bearer ${data.access_token}` }
      });
      const userData = await userResponse.json();
      setUser(userData);
      return true;
    }
    return false;
  };

  const logout = () => {
    localStorage.removeItem('auth_token');
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
```

## Form Handling

### Employee Creation Form

```javascript
import { useState } from 'react';

function CreateEmployeeForm() {
  const [formData, setFormData] = useState({
    job_number: '',
    first_name: '',
    last_name: '',
    email: '',
    department: '',
    position: '',
    hire_date: '',
    phone: '',
    address: ''
  });
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setErrors({});

    try {
      const token = localStorage.getItem('auth_token');
      const response = await fetch('/employees/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(formData)
      });

      if (response.status === 422) {
        // Validation errors
        const errorData = await response.json();
        const fieldErrors = {};
        errorData.detail.forEach(error => {
          fieldErrors[error.loc[1]] = error.msg;
        });
        setErrors(fieldErrors);
      } else if (response.ok) {
        // Success
        alert('Employee created successfully!');
        // Reset form or redirect
      } else {
        throw new Error('Failed to create employee');
      }
    } catch (error) {
      console.error('Error:', error);
      alert('An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  return (
    <form onSubmit={handleSubmit}>
      <div>
        <label>Job Number:</label>
        <input
          type="text"
          name="job_number"
          value={formData.job_number}
          onChange={handleChange}
          required
        />
        {errors.job_number && <span className="error">{errors.job_number}</span>}
      </div>

      <div>
        <label>First Name:</label>
        <input
          type="text"
          name="first_name"
          value={formData.first_name}
          onChange={handleChange}
          required
        />
        {errors.first_name && <span className="error">{errors.first_name}</span>}
      </div>

      {/* Add other fields similarly */}

      <button type="submit" disabled={loading}>
        {loading ? 'Creating...' : 'Create Employee'}
      </button>
    </form>
  );
}
```

## Real-time Updates

### Polling for Updates

```javascript
import { useState, useEffect } from 'react';

function usePollingData(endpoint, interval = 30000) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const token = localStorage.getItem('auth_token');
        const response = await fetch(endpoint, {
          headers: { 'Authorization': `Bearer ${token}` }
        });

        if (response.ok) {
          const result = await response.json();
          setData(result);
        }
      } catch (error) {
        console.error('Polling error:', error);
      } finally {
        setLoading(false);
      }
    };

    // Initial fetch
    fetchData();

    // Set up polling
    const intervalId = setInterval(fetchData, interval);

    // Cleanup
    return () => clearInterval(intervalId);
  }, [endpoint, interval]);

  return { data, loading };
}

// Usage for dashboard stats
function Dashboard() {
  const { data: stats } = usePollingData('/hr/stats', 60000); // Poll every minute

  return (
    <div>
      <h2>Dashboard</h2>
      {stats && (
        <div>
          <p>Total Employees: {stats.total_employees}</p>
          <p>Open Tickets: {stats.open_tickets}</p>
        </div>
      )}
    </div>
  );
}
```

## File Structure Recommendations

```
frontend/
├── src/
│   ├── api/
│   │   ├── client.js          # Axios/API client setup
│   │   ├── auth.js            # Authentication API calls
│   │   ├── employees.js       # Employee API calls
│   │   ├── tickets.js         # Ticket API calls
│   │   └── dashboard.js       # Dashboard API calls
│   ├── components/
│   │   ├── auth/
│   │   │   ├── LoginForm.js
│   │   │   └── ProtectedRoute.js
│   │   ├── employees/
│   │   │   ├── EmployeeList.js
│   │   │   ├── EmployeeForm.js
│   │   │   └── EmployeeDetail.js
│   │   ├── tickets/
│   │   │   ├── TicketList.js
│   │   │   ├── TicketForm.js
│   │   │   └── TicketDetail.js
│   │   └── dashboard/
│   │       ├── Dashboard.js
│   │       └── StatsCard.js
│   ├── context/
│   │   └── AuthContext.js
│   ├── hooks/
│   │   ├── useAPI.js
│   │   └── useAuth.js
│   ├── utils/
│   │   ├── constants.js       # API endpoints, roles, etc.
│   │   └── helpers.js         # Utility functions
│   └── App.js
├── public/
└── package.json
```

## Environment Configuration

Create environment files for different stages:

```javascript
// .env.development
REACT_APP_API_BASE_URL=http://localhost:8000

// .env.production
REACT_APP_API_BASE_URL=https://api.yourdomain.com
```

## Testing

### Unit Testing API Calls

```javascript
import { render, screen, waitFor } from '@testing-library/react';
import { rest } from 'msw';
import { setupServer } from 'msw/node';
import EmployeeList from './EmployeeList';

// Mock API server
const server = setupServer(
  rest.get('/employees/', (req, res, ctx) => {
    return res(ctx.json({
      items: [
        {
          id: '1',
          first_name: 'John',
          last_name: 'Doe',
          email: 'john@example.com'
        }
      ],
      total: 1,
      skip: 0,
      limit: 100
    }));
  })
);

beforeAll(() => server.listen());
afterEach(() => server.resetHandlers());
afterAll(() => server.close());

test('loads and displays employees', async () => {
  render(<EmployeeList />);

  await waitFor(() => {
    expect(screen.getByText('John Doe')).toBeInTheDocument();
  });
});
```

## Deployment Considerations

1. **CORS Configuration**: Ensure frontend domain is whitelisted
2. **HTTPS**: Use HTTPS in production for security
3. **Token Storage**: Consider more secure storage than localStorage
4. **Error Boundaries**: Implement React error boundaries
5. **Loading States**: Provide good UX during API calls
6. **Offline Support**: Consider service workers for offline functionality

## Next Steps

1. Set up your frontend project (React, Vue, Angular, etc.)
2. Implement authentication flow
3. Create basic components using mock data
4. Replace mock data with real API calls
5. Add error handling and loading states
6. Implement role-based UI rendering
7. Add real-time updates where needed
8. Test thoroughly and deploy
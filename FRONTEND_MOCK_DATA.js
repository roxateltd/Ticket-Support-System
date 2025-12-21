/**
 * Mock Data for Frontend Development
 *
 * This file contains sample data structures and mock API responses for frontend development and testing.
 */

// Mock employee data
const mockEmployees = [
  {
    id: "550e8400-e29b-41d4-a716-446655440001",
    job_number: "EMP001",
    first_name: "John",
    last_name: "Doe",
    email: "john.doe@company.com",
    department: "Engineering",
    position: "Senior Software Engineer",
    hire_date: "2023-01-15",
    phone: "+1-555-0101",
    address: "123 Tech Street, Silicon Valley, CA",
    is_active: true,
    created_at: "2023-01-15T08:00:00Z",
    updated_at: "2025-12-01T10:30:00Z"
  },
  {
    id: "550e8400-e29b-41d4-a716-446655440002",
    job_number: "EMP002",
    first_name: "Jane",
    last_name: "Smith",
    email: "jane.smith@company.com",
    department: "Human Resources",
    position: "HR Manager",
    hire_date: "2022-03-20",
    phone: "+1-555-0102",
    address: "456 HR Avenue, Business District, NY",
    is_active: true,
    created_at: "2022-03-20T09:00:00Z",
    updated_at: "2025-11-15T14:20:00Z"
  },
  {
    id: "550e8400-e29b-41d4-a716-446655440003",
    job_number: "EMP003",
    first_name: "Mike",
    last_name: "Johnson",
    email: "mike.johnson@company.com",
    department: "Marketing",
    position: "Marketing Specialist",
    hire_date: "2024-06-10",
    phone: "+1-555-0103",
    address: "789 Creative Blvd, Arts District, LA",
    is_active: true,
    created_at: "2024-06-10T10:00:00Z",
    updated_at: "2025-09-20T16:45:00Z"
  },
  {
    id: "550e8400-e29b-41d4-a716-446655440004",
    job_number: "EMP004",
    first_name: "Sarah",
    last_name: "Williams",
    email: "sarah.williams@company.com",
    department: "Finance",
    position: "Financial Analyst",
    hire_date: "2023-09-05",
    phone: "+1-555-0104",
    address: "321 Money Lane, Financial District, NY",
    is_active: true,
    created_at: "2023-09-05T11:00:00Z",
    updated_at: "2025-10-10T13:15:00Z"
  },
  {
    id: "550e8400-e29b-41d4-a716-446655440005",
    job_number: "EMP005",
    first_name: "David",
    last_name: "Brown",
    email: "david.brown@company.com",
    department: "Engineering",
    position: "DevOps Engineer",
    hire_date: "2024-02-14",
    phone: "+1-555-0105",
    address: "654 Cloud Street, Tech Hub, TX",
    is_active: true,
    created_at: "2024-02-14T12:00:00Z",
    updated_at: "2025-08-30T09:30:00Z"
  }
];

// Mock paginated employees response
const mockEmployeesResponse = {
  items: mockEmployees,
  total: 5,
  skip: 0,
  limit: 100
};

// Mock ticket data
const mockTickets = [
  {
    id: "660e8400-e29b-41d4-a716-446655440001",
    employee_id: "550e8400-e29b-41d4-a716-446655440001",
    employee: {
      id: "550e8400-e29b-41d4-a716-446655440001",
      first_name: "John",
      last_name: "Doe",
      email: "john.doe@company.com",
      department: "Engineering"
    },
    title: "Request for Annual Leave",
    description: "I would like to request 10 days of annual leave from December 23, 2025 to January 2, 2026 for holiday vacation.",
    status: "open",
    priority: "medium",
    category: "Leave Request",
    created_at: "2025-12-15T09:00:00Z",
    updated_at: "2025-12-15T09:00:00Z",
    is_deleted: false
  },
  {
    id: "660e8400-e29b-41d4-a716-446655440002",
    employee_id: "550e8400-e29b-41d4-a716-446655440002",
    employee: {
      id: "550e8400-e29b-41d4-a716-446655440002",
      first_name: "Jane",
      last_name: "Smith",
      email: "jane.smith@company.com",
      department: "Human Resources"
    },
    title: "Equipment Request - New Laptop",
    description: "My current laptop is 4 years old and experiencing performance issues. Requesting approval for a new laptop.",
    status: "in_progress",
    priority: "high",
    category: "Equipment Request",
    created_at: "2025-12-10T14:30:00Z",
    updated_at: "2025-12-12T11:15:00Z",
    is_deleted: false
  },
  {
    id: "660e8400-e29b-41d4-a716-446655440003",
    employee_id: "550e8400-e29b-41d4-a716-446655440003",
    employee: {
      id: "550e8400-e29b-41d4-a716-446655440003",
      first_name: "Mike",
      last_name: "Johnson",
      email: "mike.johnson@company.com",
      department: "Marketing"
    },
    title: "Training Request - Digital Marketing Course",
    description: "I would like to attend the Advanced Digital Marketing course scheduled for January 2026.",
    status: "resolved",
    priority: "low",
    category: "Training Request",
    created_at: "2025-11-28T16:45:00Z",
    updated_at: "2025-12-05T10:20:00Z",
    is_deleted: false
  },
  {
    id: "660e8400-e29b-41d4-a716-446655440004",
    employee_id: "550e8400-e29b-41d4-a716-446655440004",
    employee: {
      id: "550e8400-e29b-41d4-a716-446655440004",
      first_name: "Sarah",
      last_name: "Williams",
      email: "sarah.williams@company.com",
      department: "Finance"
    },
    title: "Salary Review Discussion",
    description: "Requesting a meeting to discuss my annual performance review and salary adjustment.",
    status: "open",
    priority: "medium",
    category: "Compensation",
    created_at: "2025-12-18T08:15:00Z",
    updated_at: "2025-12-18T08:15:00Z",
    is_deleted: false
  },
  {
    id: "660e8400-e29b-41d4-a716-446655440005",
    employee_id: "550e8400-e29b-41d4-a716-446655440005",
    employee: {
      id: "550e8400-e29b-41d4-a716-446655440005",
      first_name: "David",
      last_name: "Brown",
      email: "david.brown@company.com",
      department: "Engineering"
    },
    title: "Remote Work Policy Inquiry",
    description: "Question about the updated remote work policy and eligibility criteria.",
    status: "closed",
    priority: "low",
    category: "Policy Inquiry",
    created_at: "2025-12-01T13:30:00Z",
    updated_at: "2025-12-08T15:45:00Z",
    is_deleted: false
  }
];

// Mock paginated tickets response
const mockTicketsResponse = {
  items: mockTickets,
  total: 5,
  skip: 0,
  limit: 100
};

// Mock dashboard statistics
const mockDashboardStats = {
  total_employees: 150,
  active_employees: 145,
  total_tickets: 234,
  open_tickets: 45,
  resolved_tickets: 177,
  avg_resolution_time: 3.2
};

// Mock ticket status distribution
const mockStatusDistribution = {
  open: 45,
  in_progress: 12,
  resolved: 177,
  closed: 12
};

// Mock ticket priority distribution
const mockPriorityDistribution = {
  low: 89,
  medium: 123,
  high: 22
};

// Mock employee overview
const mockEmployeeOverview = {
  departments: [
    { name: "Engineering", count: 45 },
    { name: "Human Resources", count: 12 },
    { name: "Marketing", count: 18 },
    { name: "Finance", count: 15 },
    { name: "Operations", count: 22 },
    { name: "Sales", count: 33 }
  ],
  recent_hires: [
    {
      id: "550e8400-e29b-41d4-a716-446655440006",
      first_name: "Emily",
      last_name: "Davis",
      department: "Engineering",
      hire_date: "2025-12-01"
    },
    {
      id: "550e8400-e29b-41d4-a716-446655440007",
      first_name: "Robert",
      last_name: "Wilson",
      department: "Sales",
      hire_date: "2025-11-15"
    }
  ]
};

// Mock recent tickets
const mockRecentTickets = [
  {
    id: "660e8400-e29b-41d4-a716-446655440001",
    title: "Request for Annual Leave",
    employee_name: "John Doe",
    department: "Engineering",
    status: "open",
    priority: "medium",
    created_at: "2025-12-15T09:00:00Z"
  },
  {
    id: "660e8400-e29b-41d4-a716-446655440004",
    title: "Salary Review Discussion",
    employee_name: "Sarah Williams",
    department: "Finance",
    status: "open",
    priority: "medium",
    created_at: "2025-12-18T08:15:00Z"
  }
];

// Mock authentication responses
const mockAuthResponses = {
  login: {
    success: {
      access_token: "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzdWIiOiI1NTBlODQwMC1lMjliLTQxZDQtYTcxNi00NDY2NTU0NDAwMDEiLCJleHAiOjE3MzQ2ODg4MDB9.mock_token",
      token_type: "bearer"
    },
    error: {
      detail: "Incorrect username or password"
    }
  },

  user: {
    hr_user: {
      id: "550e8400-e29b-41d4-a716-446655440001",
      username: "hr_user",
      email: "hr@company.com",
      role: "hr",
      is_active: true,
      created_at: "2023-01-01T00:00:00Z"
    },
    admin_user: {
      id: "550e8400-e29b-41d4-a716-446655440002",
      username: "admin",
      email: "admin@company.com",
      role: "admin",
      is_active: true,
      created_at: "2023-01-01T00:00:00Z"
    }
  }
};

// Mock error responses
const mockErrors = {
  validation_error: {
    detail: [
      {
        loc: ["body", "email"],
        msg: "value is not a valid email address",
        type: "value_error.email"
      }
    ],
    type: "validation_error",
    timestamp: "2025-12-20T10:00:00Z"
  },

  authentication_error: {
    detail: "Incorrect username or password",
    type: "invalid_credentials",
    timestamp: "2025-12-20T10:00:00Z"
  },

  authorization_error: {
    detail: "Insufficient permissions",
    type: "insufficient_permissions",
    timestamp: "2025-12-20T10:00:00Z"
  },

  not_found_error: {
    detail: "Employee not found",
    type: "employee_not_found",
    timestamp: "2025-12-20T10:00:00Z"
  },

  rate_limit_error: {
    detail: "Too many requests",
    type: "rate_limit_exceeded",
    timestamp: "2025-12-20T10:00:00Z"
  }
};

// Mock API service for frontend development
class MockAPIService {
  constructor() {
    this.baseURL = 'http://localhost:8000';
    this.authToken = localStorage.getItem('auth_token') || '';
  }

  // Authentication
  async login(credentials) {
    // Simulate API delay
    await new Promise(resolve => setTimeout(resolve, 500));

    if (credentials.username === 'admin' && credentials.password === 'admin123') {
      this.authToken = mockAuthResponses.login.success.access_token;
      localStorage.setItem('auth_token', this.authToken);
      return mockAuthResponses.login.success;
    } else {
      throw new Error('Incorrect username or password');
    }
  }

  // Employees
  async getEmployees(params = {}) {
    await new Promise(resolve => setTimeout(resolve, 300));
    return mockEmployeesResponse;
  }

  async getEmployee(id) {
    await new Promise(resolve => setTimeout(resolve, 200));
    const employee = mockEmployees.find(emp => emp.id === id);
    if (!employee) {
      throw new Error('Employee not found');
    }
    return employee;
  }

  async createEmployee(employeeData) {
    await new Promise(resolve => setTimeout(resolve, 400));
    const newEmployee = {
      ...employeeData,
      id: `mock-${Date.now()}`,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString()
    };
    return newEmployee;
  }

  // Tickets
  async getTickets(params = {}) {
    await new Promise(resolve => setTimeout(resolve, 300));
    return mockTicketsResponse;
  }

  async getTicket(id) {
    await new Promise(resolve => setTimeout(resolve, 200));
    const ticket = mockTickets.find(t => t.id === id);
    if (!ticket) {
      throw new Error('Ticket not found');
    }
    return ticket;
  }

  // Dashboard
  async getDashboardStats() {
    await new Promise(resolve => setTimeout(resolve, 250));
    return mockDashboardStats;
  }

  async getStatusDistribution() {
    await new Promise(resolve => setTimeout(resolve, 200));
    return mockStatusDistribution;
  }

  async getPriorityDistribution() {
    await new Promise(resolve => setTimeout(resolve, 200));
    return mockPriorityDistribution;
  }
}

// Export for use in frontend
export {
  MockAPIService,
  mockEmployees,
  mockTickets,
  mockDashboardStats,
  mockErrors,
  mockAuthResponses,
  mockEmployeeOverview,
  mockRecentTickets
};
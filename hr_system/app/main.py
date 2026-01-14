from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware
from fastapi.responses import JSONResponse, HTMLResponse, Response
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.middleware import SlowAPIMiddleware
from slowapi.errors import RateLimitExceeded
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import time
from app.database import engine, Base
from app.routes import auth, employees, tickets, hr_dashboard, api_keys, calls
from app.models import Employee, HRUser, Ticket, APIKey, Call
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=getattr(logging, os.getenv("LOG_LEVEL", "INFO").upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("app.log") if not os.getenv("DEBUG", "False").lower() == "true" else logging.NullHandler()
    ]
)

logger = logging.getLogger(__name__)

# Prometheus metrics
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_LATENCY = Histogram('http_request_duration_seconds', 'HTTP request latency', ['method', 'endpoint'])
DB_CONNECTIONS = Counter('db_connections_total', 'Total database connections')
ACTIVE_USERS = Counter('active_users_total', 'Total active users')

# Rate limiting
limiter = Limiter(key_func=get_remote_address)

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="HR Support Ticket System",
    description="A comprehensive FastAPI backend for HR ticket management with role-based access control",
    version="1.0.0",
    docs_url="/docs" if os.getenv("DEBUG", "False").lower() == "true" else None,
    redoc_url="/redoc" if os.getenv("DEBUG", "False").lower() == "true" else None,
    openapi_url="/openapi.json" if os.getenv("DEBUG", "False").lower() == "true" else None,
)

# Rate limiting middleware
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:8000,http://localhost:8080").split(","),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Trusted host middleware (production only)
if not os.getenv("DEBUG", "False").lower() == "true":
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=os.getenv("ALLOWED_HOSTS", "yourdomain.com,api.yourdomain.com").split(",")
    )

# HTTPS redirect middleware (production only)
if os.getenv("FORCE_HTTPS", "False").lower() == "true":
    app.add_middleware(HTTPSRedirectMiddleware)

# Prometheus metrics middleware
@app.middleware("http")
async def metrics_middleware(request, call_next):
    start_time = time.time()

    response = await call_next(request)

    # Record metrics
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code
    ).inc()

    REQUEST_LATENCY.labels(
        method=request.method,
        endpoint=request.url.path
    ).observe(time.time() - start_time)

    return response

# Security headers middleware
@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)

    # Security headers
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    # Allow Tailwind CDN, inline styles, and inline scripts
    response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.tailwindcss.com; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:;"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

    return response

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(api_keys.router, prefix="/api-keys", tags=["API Keys"])
app.include_router(employees.router, prefix="/employees", tags=["Employees"])
app.include_router(tickets.router, prefix="/tickets", tags=["Tickets"])
app.include_router(calls.router, prefix="/calls", tags=["Calls"])
app.include_router(hr_dashboard.router, prefix="/hr", tags=["HR Dashboard"])

@app.get("/test-auth", response_class=HTMLResponse)
async def test_auth():
    """Test authentication page"""
    with open('/tmp/test_auth.html', 'r') as f:
        return HTMLResponse(content=f.read())

@app.get("/employees-page", response_class=HTMLResponse)
async def employees_page():
    """Employees management page"""
    html_content = r"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Employees - HR Support System</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <style>
            body { background: #f5f5f7; }
            .apple-card {
                background: rgba(255, 255, 255, 0.8);
                border: 1px solid rgba(0, 0, 0, 0.05);
                backdrop-filter: blur(20px);
                transition: all 0.3s ease;
            }
            .apple-card:hover {
                background: rgba(255, 255, 255, 0.9);
                border-color: rgba(0, 0, 0, 0.1);
                box-shadow: 0 10px 40px rgba(0, 0, 0, 0.06);
            }
        </style>
        <script>
            const departments = ['Human Resources', 'Finance', 'Information Technology', 'Operations', 'Sales', 'Marketing', 'Customer Service', 'Research & Development', 'Legal', 'Procurement'];
            let currentEmployees = [];
            let allEmployees = [];
            let currentEditEmployeeId = null;

            window.addEventListener('DOMContentLoaded', function() {
                const token = localStorage.getItem('token');
                if (!token) {
                    alert('Please login first');
                    window.location.href = '/login';
                    return;
                }
                loadEmployees();
            });

            async function loadEmployees() {
                const token = localStorage.getItem('token');
                try {
                    const response = await fetch('/employees/?skip=0&limit=100', {
                        method: 'GET',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });

                    if (response.status === 401) {
                        alert('Session expired. Please login again.');
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    const data = await response.json();
                    allEmployees = data.employees || [];
                    currentEmployees = allEmployees;
                    displayEmployees(currentEmployees);
                } catch (error) {
                    console.error('Error loading employees:', error);
                    document.getElementById('employee-list').innerHTML = 
                        `<div class="text-red-500 p-4">Error: ${error.message}</div>`;
                }
            }

            function displayEmployees(employees) {
                const container = document.getElementById('employee-list');
                
                if (employees.length === 0) {
                    container.innerHTML = `<div class="text-center py-12 text-gray-500">No employees found</div>`;
                    return;
                }

                document.getElementById('employee-count').textContent = employees.length;

                const html = employees.map(emp => `
                    <div class="apple-card rounded-2xl p-5 border">
                        <div class="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4">
                            <div class="flex-1 min-w-0">
                                <div class="flex items-center gap-3 mb-2">
                                    <h3 class="text-lg font-semibold text-gray-900">${emp.first_name} ${emp.last_name}</h3>
                                    <span class="text-xs px-2.5 py-1 rounded-full ${emp.is_active ? 'text-green-600 bg-green-50' : 'text-gray-400 bg-gray-50'}">${emp.is_active ? 'Active' : 'Inactive'}</span>
                                </div>
                                <div class="text-sm text-gray-600 space-y-1">
                                    <p><span class="font-medium text-gray-700">Job #:</span> ${emp.job_number}</p>
                                    <p><span class="font-medium text-gray-700">Email:</span> ${emp.email}</p>
                                    <p><span class="font-medium text-gray-700">Department:</span> ${emp.department || 'N/A'}</p>
                                    <p><span class="font-medium text-gray-700">Position:</span> ${emp.position || 'N/A'}</p>
                                </div>
                            </div>
                            <div class="flex gap-2 sm:flex-col">
                                <button onclick="showEditForm('${emp.id}')" class="flex-1 px-4 py-2 bg-blue-50 hover:bg-blue-100 text-blue-600 rounded-lg font-medium transition-colors text-sm">
                                    Edit
                                </button>
                                <button onclick="deleteEmployee('${emp.id}')" class="flex-1 px-4 py-2 bg-red-50 hover:bg-red-100 text-red-600 rounded-lg font-medium transition-colors text-sm">
                                    Delete
                                </button>
                            </div>
                        </div>
                    </div>
                `).join('');

                container.innerHTML = html;
            }

            function filterByDepartment(department) {
                if (department === '') {
                    displayEmployees(allEmployees);
                } else {
                    const filteredEmployees = allEmployees.filter(emp => emp.department === department);
                    displayEmployees(filteredEmployees);
                }
            }

            function logout() {
                localStorage.removeItem('token');
                window.location.href = '/login';
            }

            function showCreateForm() {
                const departmentSelect = document.getElementById('department');
                departmentSelect.innerHTML = '<option value="">Select Department</option>';
                departments.forEach(dept => {
                    const option = document.createElement('option');
                    option.value = dept;
                    option.textContent = dept;
                    departmentSelect.appendChild(option);
                });
                const modal = document.getElementById('create-modal');
                modal.classList.remove('hidden');
                modal.style.display = 'flex';
            }

            function hideCreateForm() {
                const modal = document.getElementById('create-modal');
                if (modal) {
                    modal.classList.add('hidden');
                    modal.style.display = 'none';
                }
                const form = document.getElementById('create-form');
                if (form) {
                    form.reset();
                }
            }

            async function createEmployee(event) {
                event.preventDefault();
                const token = localStorage.getItem('token');
                
                const formData = {
                    job_number: document.getElementById('job_number').value,
                    first_name: document.getElementById('first_name').value,
                    last_name: document.getElementById('last_name').value,
                    email: document.getElementById('email').value,
                    department: document.getElementById('department').value,
                    position: document.getElementById('position').value,
                    phone: document.getElementById('phone').value || null,
                    hire_date: document.getElementById('hire_date').value || null,
                    salary: document.getElementById('salary').value ? parseFloat(document.getElementById('salary').value) : null,
                    annual_leave_balance: document.getElementById('annual_leave_balance').value ? parseInt(document.getElementById('annual_leave_balance').value) : 0,
                    password: document.getElementById('password').value || null,
                    is_active: document.getElementById('is_active').checked
                };

                try {
                    const response = await fetch('/employees/', {
                        method: 'POST',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(formData)
                    });

                    if (response.status === 401) {
                        alert('Session expired. Please login again.');
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    const data = await response.json();

                    if (response.ok) {
                        alert('Employee created successfully!');
                        hideCreateForm();
                        // Reload the employees list and redirect to dashboard
                        setTimeout(() => {
                            window.location.href = '/';
                        }, 1000);
                    } else {
                        alert('Error: ' + (data.detail || JSON.stringify(data)));
                    }
                } catch (error) {
                    alert('Error creating employee: ' + error.message);
                    console.error('Error:', error);
                }
            }

            function showDetailView(employeeId) {
                const employee = currentEmployees.find(e => e.id === employeeId);
                if (!employee) return;

                document.getElementById('detail-emp-job-number').textContent = employee.job_number;
                document.getElementById('detail-emp-first-name').textContent = employee.first_name;
                document.getElementById('detail-emp-last-name').textContent = employee.last_name;
                document.getElementById('detail-emp-email').textContent = employee.email;
                document.getElementById('detail-emp-department').textContent = employee.department || 'N/A';
                document.getElementById('detail-emp-position').textContent = employee.position || 'N/A';
                document.getElementById('detail-emp-phone').textContent = employee.phone || 'N/A';
                document.getElementById('detail-emp-hire-date').textContent = employee.hire_date ? new Date(employee.hire_date).toLocaleDateString() : 'N/A';
                document.getElementById('detail-emp-salary').textContent = employee.salary ? '$' + parseFloat(employee.salary).toFixed(2) : 'N/A';
                document.getElementById('detail-emp-leave-balance').textContent = employee.annual_leave_balance || 0;
                document.getElementById('detail-emp-status').textContent = employee.is_active ? 'Active' : 'Inactive';
                
                const modal = document.getElementById('employee-detail-modal');
                modal.classList.remove('hidden');
                modal.style.display = 'flex';
                modal.style.position = 'fixed';
                modal.style.top = '0';
                modal.style.left = '0';
                modal.style.right = '0';
                modal.style.bottom = '0';
                modal.style.backgroundColor = 'rgba(0, 0, 0, 0.5)';
                modal.style.zIndex = '9999';
                modal.style.alignItems = 'center';
                modal.style.justifyContent = 'center';
            }

            function hideDetailView() {
                const modal = document.getElementById('employee-detail-modal');
                if (modal) {
                    modal.classList.add('hidden');
                    modal.style.display = 'none';
                }
            }

            function showEditForm(employeeId) {
                currentEditEmployeeId = employeeId;
                const employee = currentEmployees.find(e => e.id === employeeId);
                
                if (!employee) {
                    alert('Employee not found');
                    return;
                }

                // Populate form with current values
                document.getElementById('edit_job_number').value = employee.job_number;
                document.getElementById('edit_first_name').value = employee.first_name;
                document.getElementById('edit_last_name').value = employee.last_name;
                document.getElementById('edit_email').value = employee.email;
                document.getElementById('edit_position').value = employee.position || '';
                document.getElementById('edit_phone').value = employee.phone || '';
                document.getElementById('edit_hire_date').value = employee.hire_date ? employee.hire_date.split('T')[0] : '';
                document.getElementById('edit_salary').value = employee.salary || '';
                document.getElementById('edit_annual_leave_balance').value = employee.annual_leave_balance || 0;
                document.getElementById('edit_password').value = '';
                document.getElementById('edit_is_active').checked = employee.is_active;

                // Populate departments dropdown
                const departmentSelect = document.getElementById('edit_department');
                departmentSelect.innerHTML = '<option value="">Select Department</option>';
                departments.forEach(dept => {
                    const option = document.createElement('option');
                    option.value = dept;
                    option.textContent = dept;
                    departmentSelect.appendChild(option);
                });
                document.getElementById('edit_department').value = employee.department || '';

                const modal = document.getElementById('employee-edit-modal');
                modal.classList.remove('hidden');
                modal.style.display = 'flex !important';
            }

            function hideEditForm() {
                const modal = document.getElementById('employee-edit-modal');
                modal.classList.add('hidden');
                modal.style.display = 'none !important';
                document.getElementById('edit-employee-form').reset();
                currentEditEmployeeId = null;
            }

            async function updateEmployee(event) {
                event.preventDefault();
                const token = localStorage.getItem('token');
                
                const formData = {
                    job_number: document.getElementById('edit_job_number').value,
                    first_name: document.getElementById('edit_first_name').value,
                    last_name: document.getElementById('edit_last_name').value,
                    email: document.getElementById('edit_email').value,
                    department: document.getElementById('edit_department').value || null,
                    position: document.getElementById('edit_position').value || null,
                    phone: document.getElementById('edit_phone').value || null,
                    hire_date: document.getElementById('edit_hire_date').value || null,
                    salary: document.getElementById('edit_salary').value ? parseFloat(document.getElementById('edit_salary').value) : null,
                    annual_leave_balance: document.getElementById('edit_annual_leave_balance').value ? parseInt(document.getElementById('edit_annual_leave_balance').value) : 0,
                    is_active: document.getElementById('edit_is_active').checked
                };

                // Only include password if provided
                const password = document.getElementById('edit_password').value;
                if (password) {
                    formData.password = password;
                }

                try {
                    const response = await fetch(`/employees/${currentEditEmployeeId}`, {
                        method: 'PUT',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(formData)
                    });

                    if (response.status === 401) {
                        alert('Session expired. Please login again.');
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    if (response.ok) {
                        alert('Employee updated successfully!');
                        hideEditForm();
                        loadEmployees();
                    } else {
                        const data = await response.json();
                        alert('Error: ' + (data.detail || JSON.stringify(data)));
                    }
                } catch (error) {
                    alert('Error updating employee: ' + error.message);
                }
            }

            async function deleteEmployee(employeeId) {
                if (!confirm('Are you sure you want to delete this employee?')) {
                    return;
                }

                const token = localStorage.getItem('token');
                try {
                    const response = await fetch(`/employees/${employeeId}`, {
                        method: 'DELETE',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });

                    if (response.status === 401) {
                        alert('Session expired. Please login again.');
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    if (response.ok) {
                        alert('Employee deleted successfully!');
                        loadEmployees();
                    } else {
                        const data = await response.json();
                        alert('Error: ' + (data.detail || JSON.stringify(data)));
                    }
                } catch (error) {
                    alert('Error deleting employee: ' + error.message);
                    console.error('Error:', error);
                }
            }
        </script>
    </head>
    <body>
        <!-- Navigation -->
        <nav class="sticky top-0 z-50 backdrop-filter backdrop-blur-xl bg-white/60 border-b border-gray-200/50">
            <div class="max-w-6xl mx-auto px-4 sm:px-6 py-3">
                <div class="flex items-center justify-between">
                    <div class="flex items-center gap-2">
                        <div class="w-8 h-8 rounded-lg bg-gray-900 flex items-center justify-center">
                            <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                            </svg>
                        </div>
                        <h1 class="text-lg font-semibold text-gray-900">HR Support</h1>
                    </div>
                    <div class="flex items-center gap-2">
                        <a href="/" class="text-sm text-gray-600 hover:text-gray-900 px-3 py-1.5 rounded-lg hover:bg-gray-100 transition-colors">Dashboard</a>
                        <button onclick="logout()" class="text-sm text-gray-600 hover:text-gray-900 px-3 py-1.5 rounded-lg hover:bg-gray-100 transition-colors">Logout</button>
                    </div>
                </div>
            </div>
        </nav>

        <!-- Main Content -->
        <main class="max-w-6xl mx-auto px-4 sm:px-6 py-6 sm:py-10">
            <!-- Header -->
            <div class="mb-8 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div>
                    <h2 class="text-4xl font-semibold text-gray-900 mb-2">Employee Management</h2>
                    <p class="text-gray-500">Manage and view all employees</p>
                </div>
                <button onclick="showCreateForm()" class="bg-gray-900 hover:bg-black text-white px-6 py-2.5 rounded-lg font-medium transition-colors whitespace-nowrap">
                    + Add Employee
                </button>
            </div>

            <!-- Stats -->
            <div class="mb-6">
                <div class="text-sm text-gray-600">Total Employees: <span id="employee-count" class="font-semibold text-gray-900">-</span></div>
            </div>

            <!-- Department Filter -->
            <div class="mb-6">
                <select id="department-filter" class="px-4 py-2 border border-gray-300 rounded-lg bg-white text-gray-900 focus:outline-none focus:ring-2 focus:ring-gray-400 text-sm" onchange="filterByDepartment(this.value)">
                    <option value="">All Departments</option>
                    <option value="Human Resources">Human Resources</option>
                    <option value="Finance">Finance</option>
                    <option value="Information Technology">Information Technology</option>
                    <option value="Operations">Operations</option>
                    <option value="Sales">Sales</option>
                    <option value="Marketing">Marketing</option>
                    <option value="Customer Service">Customer Service</option>
                    <option value="Research & Development">Research & Development</option>
                    <option value="Legal">Legal</option>
                    <option value="Procurement">Procurement</option>
                </select>
            </div>

            <!-- Employee List -->
            <div class="grid grid-cols-1 gap-4" id="employee-list">
                <div class="text-center py-8 text-gray-400 text-sm">Loading...</div>
            </div>
        </main>

        <!-- Create Employee Modal -->
        <div id="create-modal" class="hidden fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div class="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
                <div class="p-6 border-b border-gray-200 flex items-center justify-between sticky top-0 bg-white">
                    <h2 class="text-2xl font-bold text-gray-900">Add New Employee</h2>
                    <button onclick="hideCreateForm()" class="text-gray-400 hover:text-gray-600">
                        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                        </svg>
                    </button>
                </div>
                
                <form id="create-form" onsubmit="createEmployee(event)" class="p-6">
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Job Number *</label>
                            <input type="text" id="job_number" required 
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Email *</label>
                            <input type="email" id="email" required 
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">First Name *</label>
                            <input type="text" id="first_name" required 
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Last Name *</label>
                            <input type="text" id="last_name" required 
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Department *</label>
                            <select id="department" required 
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                                <option value="">Select Department</option>
                            </select>
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Position *</label>
                            <input type="text" id="position" required 
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Phone</label>
                            <input type="tel" id="phone" 
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Hire Date</label>
                            <input type="date" id="hire_date" 
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Salary</label>
                            <input type="number" id="salary" step="0.01" min="0" placeholder="0.00"
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Annual Leave Balance</label>
                            <input type="number" id="annual_leave_balance" min="0" value="0" placeholder="0"
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div class="md:col-span-2">
                            <label class="block text-sm font-medium text-gray-700 mb-2">Password</label>
                            <input type="password" id="password" placeholder="Enter employee password"
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div class="md:col-span-2">
                            <label class="flex items-center space-x-2">
                                <input type="checkbox" id="is_active" checked 
                                    class="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500">
                                <span class="text-sm font-medium text-gray-700">Active Employee</span>
                            </label>
                        </div>
                    </div>
                    
                    <div class="flex items-center justify-end space-x-3 mt-6 pt-6 border-t border-gray-200">
                        <button type="button" onclick="hideCreateForm()" 
                            class="px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors">
                            Cancel
                        </button>
                        <button type="submit" 
                            class="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors">
                            Create Employee
                        </button>
                    </div>
                </form>
            </div>

            <!-- Employee Detail Modal -->
            <div id="employee-detail-modal" class="hidden fixed inset-0 bg-black/50 z-50 flex items-center justify-center">
                <div class="bg-white rounded-2xl shadow-2xl w-full max-w-2xl mx-4 max-h-[90vh] overflow-y-auto">
                    <div class="sticky top-0 bg-white border-b border-gray-200 px-8 py-6">
                        <div class="flex items-center justify-between">
                            <h2 class="text-2xl font-bold text-gray-900">Employee Details</h2>
                            <button onclick="hideDetailView()" class="text-gray-400 hover:text-gray-600">
                                <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                                </svg>
                            </button>
                        </div>
                    </div>
                    <div class="px-8 py-6 space-y-6">
                        <div class="grid grid-cols-2 gap-6">
                            <div>
                                <label class="block text-sm font-medium text-gray-500 mb-1">Job Number</label>
                                <p id="detail-emp-job-number" class="text-gray-900">-</p>
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-500 mb-1">Email</label>
                                <p id="detail-emp-email" class="text-gray-900">-</p>
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-500 mb-1">First Name</label>
                                <p id="detail-emp-first-name" class="text-gray-900">-</p>
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-500 mb-1">Last Name</label>
                                <p id="detail-emp-last-name" class="text-gray-900">-</p>
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-500 mb-1">Department</label>
                                <p id="detail-emp-department" class="text-gray-900">-</p>
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-500 mb-1">Position</label>
                                <p id="detail-emp-position" class="text-gray-900">-</p>
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-500 mb-1">Phone</label>
                                <p id="detail-emp-phone" class="text-gray-900">-</p>
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-500 mb-1">Hire Date</label>
                                <p id="detail-emp-hire-date" class="text-gray-900">-</p>
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-500 mb-1">Salary</label>
                                <p id="detail-emp-salary" class="text-gray-900">-</p>
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-500 mb-1">Annual Leave Balance</label>
                                <p id="detail-emp-leave-balance" class="text-gray-900">-</p>
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-500 mb-1">Status</label>
                                <p id="detail-emp-status" class="text-gray-900">-</p>
                            </div>
                        </div>
                    </div>
                    <div class="flex items-center justify-end space-x-3 bg-gray-50 px-8 py-4 border-t border-gray-200 rounded-b-2xl">
                        <button type="button" onclick="hideDetailView()" 
                            class="px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-100 transition-colors">
                            Close
                        </button>
                    </div>
                </div>
            </div>

            <!-- Employee Edit Modal -->
            <div id="employee-edit-modal" class="hidden fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4">
                <div class="bg-white rounded-2xl shadow-2xl w-full max-w-2xl mx-4 max-h-[90vh] overflow-y-auto">
                    <div class="sticky top-0 bg-white border-b border-gray-200 px-8 py-6">
                        <div class="flex items-center justify-between">
                            <h2 class="text-2xl font-bold text-gray-900">Edit Employee</h2>
                            <button onclick="hideEditForm()" class="text-gray-400 hover:text-gray-600">
                                <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                                </svg>
                            </button>
                        </div>
                    </div>
                    <form id="edit-employee-form" onsubmit="updateEmployee(event)" class="px-8 py-6">
                        <div class="grid grid-cols-2 gap-6 mb-6">
                            <div>
                                <label class="block text-sm font-medium text-gray-700 mb-2">Job Number</label>
                                <input type="text" id="edit_job_number" 
                                    class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-700 mb-2">Email</label>
                                <input type="email" id="edit_email" 
                                    class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-700 mb-2">First Name</label>
                                <input type="text" id="edit_first_name" 
                                    class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-700 mb-2">Last Name</label>
                                <input type="text" id="edit_last_name" 
                                    class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-700 mb-2">Department</label>
                                <select id="edit_department" 
                                    class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                                    <option value="">Select Department</option>
                                </select>
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-700 mb-2">Position</label>
                                <input type="text" id="edit_position" 
                                    class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-700 mb-2">Phone</label>
                                <input type="tel" id="edit_phone" 
                                    class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-700 mb-2">Hire Date</label>
                                <input type="date" id="edit_hire_date" 
                                    class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-700 mb-2">Salary</label>
                                <input type="number" id="edit_salary" step="0.01" 
                                    class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            </div>
                            <div>
                                <label class="block text-sm font-medium text-gray-700 mb-2">Annual Leave Balance</label>
                                <input type="number" id="edit_annual_leave_balance" min="0" 
                                    class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            </div>
                            <div class="md:col-span-2">
                                <label class="block text-sm font-medium text-gray-700 mb-2">Password (leave blank to keep current)</label>
                                <input type="password" id="edit_password" 
                                    class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            </div>
                            <div class="md:col-span-2">
                                <label class="flex items-center space-x-2">
                                    <input type="checkbox" id="edit_is_active" 
                                        class="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500">
                                    <span class="text-sm font-medium text-gray-700">Active Employee</span>
                                </label>
                            </div>
                        </div>
                        <div class="flex items-center justify-end space-x-3 mt-6 pt-6 border-t border-gray-200">
                            <button type="button" onclick="hideEditForm()" 
                                class="px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors">
                                Cancel
                            </button>
                            <button type="submit" 
                                class="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors">
                                Update Employee
                            </button>
                        </div>
                    </form>
                </div>
            </div>

        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.get("/create-ticket", response_class=HTMLResponse)
async def create_ticket_page():
    """Create ticket page (simplified, for new employees)"""
    html_content = r"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Create Ticket - HR Support System</title>
        <script src="https://cdn.tailwindcss.com"></script>
    </head>
    <body class="bg-gradient-to-br from-blue-50 to-indigo-100 min-h-screen">
        <div class="container mx-auto px-4 py-8">
            <!-- Header -->
            <div class="mb-8">
                <h1 class="text-4xl font-bold text-gray-900 mb-2">Create Support Ticket</h1>
                <p class="text-gray-600">For newly created employee</p>
            </div>

            <!-- Create Ticket Form -->
            <div class="bg-white rounded-2xl shadow-lg p-8 max-w-2xl mx-auto">
                <form id="create-ticket-form" onsubmit="createTicket(event)" class="space-y-6">
                    <!-- Employee Selection (Pre-filled from new employee) -->
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Employee *</label>
                        <select id="created_by_id" required class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            <option value="">Loading employees...</option>
                        </select>
                        <p id="employee-help" class="text-sm text-gray-500 mt-1"></p>
                    </div>

                    <!-- Title -->
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Title *</label>
                        <input type="text" id="title" required placeholder="Brief description of the ticket"
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                    </div>

                    <!-- Description -->
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Description *</label>
                        <textarea id="description" required rows="5" placeholder="Detailed description of the issue"
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"></textarea>
                    </div>

                    <!-- Priority -->
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Priority *</label>
                        <select id="priority" required class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            <option value="">Select Priority</option>
                            <option value="low">Low</option>
                            <option value="medium">Medium</option>
                            <option value="high">High</option>
                            <option value="urgent">Urgent</option>
                        </select>
                    </div>

                    <!-- Department (Handling Department) -->
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Department to Handle Issue *</label>
                        <select id="department" required class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            <option value="">Select Department</option>
                            <option value="HR">HR</option>
                            <option value="Finance">Finance</option>
                            <option value="IT">IT</option>
                            <option value="Operations">Operations</option>
                            <option value="General">General</option>
                        </select>
                    </div>

                    <!-- Category -->
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Category *</label>
                        <select id="category" required class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            <option value="">Select Category</option>
                            <option value="technical">Technical</option>
                            <option value="hr">HR</option>
                            <option value="admin">Admin</option>
                            <option value="other">Other</option>
                        </select>
                    </div>

                    <!-- Buttons -->
                    <div class="flex gap-4 pt-6 border-t border-gray-200">
                        <button type="button" onclick="goBack()" class="flex-1 px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors font-medium">
                            Back
                        </button>
                        <button type="submit" class="flex-1 px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors font-medium">
                            Create Ticket
                        </button>
                    </div>
                </form>

                <!-- Success Message -->
                <div id="successMsg" style="display: none;" class="mt-4 p-4 bg-green-100 border border-green-400 text-green-700 rounded-lg"></div>
                <div id="errorMsg" style="display: none;" class="mt-4 p-4 bg-red-100 border border-red-400 text-red-700 rounded-lg"></div>
            </div>
        </div>

        <script>
            let employees = [];

            // Load employees on page load
            window.addEventListener('DOMContentLoaded', function() {
                const token = localStorage.getItem('token');
                if (!token) {
                    alert('Please login first');
                    window.location.href = '/login';
                    return;
                }
                
                loadEmployees();
            });

            async function loadEmployees() {
                const token = localStorage.getItem('token');
                try {
                    const response = await fetch('/employees/?skip=0&limit=100', {
                        method: 'GET',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });

                    if (response.status === 401) {
                        alert('Session expired. Please login again.');
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    const data = await response.json();
                    employees = data.employees || [];
                    
                    // Populate select
                    const select = document.getElementById('created_by_id');
                    select.innerHTML = '<option value="">Select Employee</option>';
                    
                    employees.forEach(emp => {
                        const option = document.createElement('option');
                        option.value = emp.id;
                        option.textContent = emp.first_name + ' ' + emp.last_name + ' (' + emp.job_number + ')';
                        select.appendChild(option);
                    });

                    // After populating, check if we have a new employee ID from the URL
                    const params = new URLSearchParams(window.location.search);
                    const newEmployeeId = params.get('employeeId');
                    if (newEmployeeId) {
                        // Pre-select the new employee
                        document.getElementById('created_by_id').value = newEmployeeId;
                        const selectedOption = document.querySelector(`option[value="${newEmployeeId}"]`);
                        if (selectedOption) {
                            document.getElementById('employee-help').textContent = '✓ ' + selectedOption.textContent + ' (newly created)';
                            document.getElementById('employee-help').className = 'text-sm text-green-600 mt-1 font-medium';
                        }
                    }

                } catch (error) {
                    console.error('Error loading employees:', error);
                    document.getElementById('created_by_id').innerHTML = '<option value="">Error loading employees</option>';
                }
            }

            async function createTicket(event) {
                event.preventDefault();
                const token = localStorage.getItem('token');
                
                // Disable submit button to prevent double submission
                const submitButton = event.target.querySelector('button[type="submit"]');
                if (submitButton) {
                    submitButton.disabled = true;
                    submitButton.textContent = 'Creating...';
                }
                
                const formData = {
                    title: document.getElementById('title').value,
                    description: document.getElementById('description').value,
                    created_by_id: document.getElementById('created_by_id').value,
                    priority: document.getElementById('priority').value,
                    department: document.getElementById('department').value,
                    category: document.getElementById('category').value,
                    status: 'open'
                };

                try {
                    const response = await fetch('/tickets/', {
                        method: 'POST',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(formData)
                    });

                    if (response.status === 401) {
                        alert('Session expired. Please login again.');
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    const data = await response.json();

                    if (response.ok) {
                        const successMsg = document.getElementById('successMsg');
                        successMsg.textContent = '✓ Ticket created successfully! Redirecting...';
                        successMsg.style.display = 'block';
                        
                        // Clear stored employee info
                        localStorage.removeItem('newEmployeeId');
                        localStorage.removeItem('newEmployeeName');
                        
                        // Redirect to employees page after 2 seconds
                        setTimeout(() => {
                            window.location.href = '/employees-page';
                        }, 2000);
                    } else {
                        document.getElementById('errorMsg').textContent = '✗ Error: ' + (data.detail || JSON.stringify(data));
                        document.getElementById('errorMsg').style.display = 'block';
                        // Re-enable button on error
                        if (submitButton) {
                            submitButton.disabled = false;
                            submitButton.textContent = 'Create Ticket';
                        }
                    }
                } catch (error) {
                    document.getElementById('errorMsg').textContent = '✗ Error creating ticket: ' + error.message;
                    document.getElementById('errorMsg').style.display = 'block';
                    console.error('Error:', error);
                    // Re-enable button on error
                    if (submitButton) {
                        submitButton.disabled = false;
                        submitButton.textContent = 'Create Ticket';
                    }
                }
                }
            }

            function goBack() {
                // Clear stored employee info if going back
                localStorage.removeItem('newEmployeeId');
                localStorage.removeItem('newEmployeeName');
                window.location.href = '/employees-page';
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.get("/employee-tickets-page", response_class=HTMLResponse)
async def employee_tickets_page():
    """Personal ticket page for employees - shows only their tickets"""
    html_content = r"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>My Tickets - HR Support System</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <script>
            let currentUser = null;
            let myTickets = [];

            window.addEventListener('DOMContentLoaded', function() {
                const token = localStorage.getItem('token');
                if (!token) {
                    alert('Please login first');
                    window.location.href = '/login';
                    return;
                }
                // Get username from localStorage and display it
                const username = localStorage.getItem('username');
                if (username) {
                    document.querySelector('h1').textContent = username + "'s Tickets";
                }
                // Load tickets immediately without waiting for user info
                loadMyTickets();
            });

            async function loadMyTickets() {
                const token = localStorage.getItem('token');
                try {
                    const response = await fetch('/tickets/?skip=0&limit=100', {
                        method: 'GET',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });

                    if (response.status === 401) {
                        alert('Session expired. Please login again.');
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    const data = await response.json();
                    const allTickets = data.tickets || [];
                    
                    // For employees, the API filters automatically by email
                    // Just display all tickets returned (they're already filtered by backend)
                    myTickets = allTickets;
                    displayTickets(myTickets);
                } catch (error) {
                    console.error('Error loading tickets:', error);
                    document.getElementById('ticket-list').innerHTML = 
                        `<div class="text-red-500 p-4">Error: ${error.message}</div>`;
                }
            }

            function displayTickets(tickets) {
                const container = document.getElementById('ticket-list');
                
                if (tickets.length === 0) {
                    container.innerHTML = `
                        <div class="text-center py-12">
                            <svg class="w-16 h-16 mx-auto text-gray-300 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path>
                            </svg>
                            <p class="text-gray-500 text-lg">No tickets yet. <a href="javascript:showCreateForm()" class="text-blue-600 hover:underline">Create one now</a></p>
                        </div>
                    `;
                    return;
                }

                container.innerHTML = tickets.map(ticket => `
                    <tr class="border-b border-gray-200 hover:bg-gray-50">
                        <td class="px-6 py-4 whitespace-nowrap">
                            <code class="text-sm text-gray-600">${ticket.id.substring(0, 8)}</code>
                        </td>
                        <td class="px-6 py-4">
                            <p class="font-semibold text-gray-900">${ticket.title}</p>
                            <p class="text-sm text-gray-600">${ticket.description.substring(0, 50)}...</p>
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap">
                            <span class="px-3 py-1 rounded-full text-sm font-medium ${
                                ticket.status === 'open' ? 'bg-blue-100 text-blue-800' :
                                ticket.status === 'in_progress' ? 'bg-yellow-100 text-yellow-800' :
                                ticket.status === 'resolved' ? 'bg-green-100 text-green-800' :
                                'bg-gray-100 text-gray-800'
                            }">${ticket.status}</span>
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap">
                            <span class="px-3 py-1 rounded-full text-sm font-medium ${
                                ticket.priority === 'urgent' ? 'bg-red-100 text-red-800' :
                                ticket.priority === 'high' ? 'bg-orange-100 text-orange-800' :
                                ticket.priority === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                                'bg-green-100 text-green-800'
                            }">${ticket.priority}</span>
                        </td>
                        <td class="px-6 py-4 text-right whitespace-nowrap text-sm font-medium">
                            <button onclick="editTicket('${ticket.id}')" class="text-blue-600 hover:text-blue-900 mr-4">Edit</button>
                            <button onclick="deleteTicket('${ticket.id}')" class="text-red-600 hover:text-red-900">Delete</button>
                        </td>
                    </tr>
                `).join('');
            }

            function showCreateForm() {
                document.getElementById('create-modal').classList.remove('hidden');
            }

            function hideCreateForm() {
                document.getElementById('create-modal').classList.add('hidden');
                document.getElementById('create-form').reset();
            }

            async function createTicket(event) {
                event.preventDefault();
                const token = localStorage.getItem('token');
                
                // Disable submit button to prevent double submission
                const submitButton = event.target.querySelector('button[type="submit"]');
                submitButton.disabled = true;
                submitButton.textContent = 'Creating...';
                
                const formData = {
                    title: document.getElementById('title').value,
                    description: document.getElementById('description').value,
                    priority: document.getElementById('priority').value || 'medium',
                    department: document.getElementById('department').value || null,
                    job_number: null,
                    name: null
                };

                try {
                    const response = await fetch('/tickets/', {
                        method: 'POST',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(formData)
                    });

                    if (response.status === 401) {
                        alert('Session expired. Please login again.');
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    const data = await response.json();

                    if (response.ok) {
                        alert('Ticket created successfully!');
                        hideCreateForm();
                        loadMyTickets();
                    } else {
                        alert('Error: ' + (data.detail || JSON.stringify(data)));
                        // Re-enable button on error
                        submitButton.disabled = false;
                        submitButton.textContent = 'Create Ticket';
                    }
                } catch (error) {
                    alert('Error creating ticket: ' + error.message);
                    console.error('Error:', error);
                    // Re-enable button on error
                    submitButton.disabled = false;
                    submitButton.textContent = 'Create Ticket';
                }
            }

            function editTicket(ticketId) {
                alert('Edit functionality coming soon');
            }

            function deleteTicket(ticketId) {
                if (!confirm('Are you sure you want to delete this ticket?')) return;
                
                const token = localStorage.getItem('token');
                fetch(`/tickets/${ticketId}`, {
                    method: 'DELETE',
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                }).then(response => {
                    if (response.ok) {
                        alert('Ticket deleted successfully!');
                        loadMyTickets();
                    } else {
                        alert('Error deleting ticket');
                    }
                });
            }

            function logout() {
                localStorage.removeItem('token');
                localStorage.removeItem('username');
                window.location.href = '/login';
            }
        </script>
    </head>
    <body class="bg-gradient-to-br from-blue-50 to-indigo-100 min-h-screen">
        <!-- Navigation -->
        <nav class="bg-white/90 border-b border-gray-200 sticky top-0 z-50">
            <div class="max-w-7xl mx-auto px-6 py-4">
                <div class="flex items-center justify-between">
                    <div class="flex items-center space-x-3">
                        <div class="w-8 h-8 bg-gradient-to-br from-blue-500 to-blue-600 rounded-xl flex items-center justify-center shadow-lg">
                            <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4"></path>
                            </svg>
                        </div>
                        <h1 class="text-2xl font-bold text-gray-900">My Tickets</h1>
                    </div>
                    <button onclick="logout()" class="px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors">
                        Logout
                    </button>
                </div>
            </div>
        </nav>

        <!-- Main Content -->
        <main class="max-w-7xl mx-auto px-6 py-8">
            <!-- Header -->
            <div class="flex items-center justify-between mb-8">
                <div>
                    <h1 class="text-4xl font-bold text-gray-900 mb-2">Loading...</h1>
                    <p class="text-gray-600">View and manage your support tickets</p>
                </div>
                <button onclick="showCreateForm()" class="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium shadow-lg">
                    + Create Ticket
                </button>
            </div>

            <!-- Tickets Table -->
            <div class="bg-white rounded-2xl shadow-lg overflow-hidden">
                <div class="overflow-x-auto">
                    <table class="min-w-full divide-y divide-gray-200">
                        <thead class="bg-gray-50">
                            <tr>
                                <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">ID</th>
                                <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Ticket</th>
                                <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                                <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Priority</th>
                                <th scope="col" class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
                            </tr>
                        </thead>
                        <tbody id="ticket-list" class="divide-y divide-gray-200">
                            <tr><td colspan="5" class="px-6 py-4 text-center text-gray-500">Loading tickets...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </main>

        <!-- Create Ticket Modal -->
        <div id="create-modal" class="hidden fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div class="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
                <div class="p-6 border-b border-gray-200 flex items-center justify-between sticky top-0 bg-white">
                    <h2 class="text-2xl font-bold text-gray-900">Create New Ticket</h2>
                    <button onclick="hideCreateForm()" class="text-gray-400 hover:text-gray-600">
                        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                        </svg>
                    </button>
                </div>
                
                <form id="create-form" onsubmit="createTicket(event)" class="p-6">
                    <div class="grid grid-cols-1 gap-6">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Title *</label>
                            <input type="text" id="title" required 
                                placeholder="Enter ticket title"
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Description *</label>
                            <textarea id="description" required 
                                placeholder="Describe the issue in detail"
                                rows="5"
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"></textarea>
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Priority *</label>
                            <select id="priority" required class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                                <option value="">Select Priority</option>
                                <option value="low">Low</option>
                                <option value="medium">Medium</option>
                                <option value="high">High</option>
                                <option value="urgent">Urgent</option>
                            </select>
                        </div>

                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Department to Handle Issue *</label>
                            <select id="department" required class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                                <option value="">Select Department</option>
                                <option value="HR">HR</option>
                                <option value="Finance">Finance</option>
                                <option value="IT">IT</option>
                                <option value="Operations">Operations</option>
                                <option value="General">General</option>
                            </select>
                        </div>

                        <div class="flex gap-4">
                            <button type="button" onclick="hideCreateForm()" class="flex-1 px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors font-medium">
                                Cancel
                            </button>
                            <button type="submit" class="flex-1 px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors font-medium">
                                Create Ticket
                            </button>
                        </div>
                    </div>
                </form>
            </div>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.get("/tickets-page", response_class=HTMLResponse)
async def tickets_page():
    """Tickets management page"""
    html_content = r"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Tickets - HR Support System</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <style>
            body { background: #f5f5f7; }
            .apple-card {
                background: rgba(255, 255, 255, 0.8);
                border: 1px solid rgba(0, 0, 0, 0.05);
                backdrop-filter: blur(20px);
                transition: all 0.3s ease;
            }
            .apple-card:hover {
                background: rgba(255, 255, 255, 0.9);
                border-color: rgba(0, 0, 0, 0.1);
                box-shadow: 0 10px 40px rgba(0, 0, 0, 0.06);
            }
        </style>
        <script>
            // Mock departments data
            const departments = [
                'Human Resources',
                'Finance',
                'Information Technology',
                'Operations',
                'Sales',
                'Marketing',
                'Customer Service',
                'Research & Development',
                'Legal',
                'Procurement'
            ];

            let allEmployees = [];
            let currentUser = null;

            window.addEventListener('DOMContentLoaded', function() {
                const token = localStorage.getItem('token');
                if (!token) {
                    alert('Please login first');
                    window.location.href = '/login';
                    return;
                }
                loadCurrentUser();
                loadTickets();
                loadEmployees();
            });

            async function loadCurrentUser() {
                const token = localStorage.getItem('token');
                try {
                    const response = await fetch('/auth/me', {
                        method: 'GET',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });

                    if (response.ok) {
                        currentUser = await response.json();
                        console.log('Logged in as:', currentUser);
                    }
                } catch (error) {
                    console.error('Error loading current user:', error);
                }
            }

            async function loadEmployees() {
                const token = localStorage.getItem('token');
                try {
                    const response = await fetch('/employees/?skip=0&limit=100', {
                        method: 'GET',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });

                    if (response.ok) {
                        const data = await response.json();
                        allEmployees = data.employees || [];
                    }
                } catch (error) {
                    console.error('Error loading employees:', error);
                }
            }

            async function loadTickets() {
                const token = localStorage.getItem('token');
                try {
                    const response = await fetch('/tickets/?skip=0&limit=100', {
                        method: 'GET',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });

                    if (response.status === 401) {
                        alert('Session expired. Please login again.');
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    const data = await response.json();
                    const tickets = data.tickets || [];
                    allTickets = tickets;  // Store original full list
                    displayTickets(tickets);
                } catch (error) {
                    console.error('Error loading tickets:', error);
                    document.getElementById('ticket-list').innerHTML = 
                        `<div class="text-red-500 p-4">Error: ${error.message}</div>`;
                }
            }

            function displayTickets(tickets) {
                const container = document.getElementById('ticket-list');
                currentTickets = tickets;
                
                if (tickets.length === 0) {
                    container.innerHTML = `<div class="text-center py-12 text-gray-500">No tickets found</div>`;
                    return;
                }

                document.getElementById('ticket-count').textContent = tickets.length;

                const getStatusColor = (status) => {
                    const normalizedStatus = (status || '').toUpperCase();
                    const colors = {
                        'OPEN': 'bg-blue-50 text-blue-600',
                        'IN_PROGRESS': 'bg-yellow-50 text-yellow-600',
                        'RESOLVED': 'bg-green-50 text-green-600',
                        'CLOSED': 'bg-gray-50 text-gray-600'
                    };
                    return colors[normalizedStatus] || 'bg-gray-50 text-gray-600';
                };

                const getPriorityColor = (priority) => {
                    const normalizedPriority = (priority || '').toUpperCase();
                    const colors = {
                        'LOW': 'bg-green-50 text-green-600',
                        'MEDIUM': 'bg-yellow-50 text-yellow-600',
                        'HIGH': 'bg-orange-50 text-orange-600',
                        'URGENT': 'bg-red-50 text-red-600'
                    };
                    return colors[normalizedPriority] || 'bg-gray-50 text-gray-600';
                };

                const html = tickets.map(ticket => `
                    <div class="apple-card rounded-2xl p-5 border cursor-pointer hover:shadow-md transition-all" onclick="goToTicket('${ticket.id}')">
                        <div class="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4">
                            <div class="flex-1 min-w-0">
                                <div class="flex items-center gap-3 mb-2">
                                    <h3 class="text-lg font-semibold text-gray-900">${ticket.title}</h3>
                                    <span class="text-xs px-2.5 py-1 rounded-full bg-gray-100 text-gray-600">${ticket.id.substring(0, 8).toUpperCase()}</span>
                                </div>
                                <p class="text-sm text-gray-600 mb-3">${ticket.description || 'No description'}</p>
                                <div class="text-sm text-gray-600 space-y-1">
                                    <p><span class="font-medium text-gray-700">Employee:</span> ${ticket.name || 'N/A'} (${ticket.job_number || 'N/A'})</p>
                                    <p><span class="font-medium text-gray-700">Department:</span> ${ticket.department || 'N/A'}</p>
                                    <p><span class="font-medium text-gray-700">Created:</span> ${new Date(ticket.created_at).toLocaleDateString()}</p>
                                </div>
                                <div class="flex gap-2 mt-3">
                                    <span class="text-xs px-2 py-1 rounded-full font-medium ${getStatusColor(ticket.status)}">${ticket.status.replace(/_/g, ' ')}</span>
                                    <span class="text-xs px-2 py-1 rounded-full font-medium ${getPriorityColor(ticket.priority)}">${ticket.priority}</span>
                                </div>
                            </div>
                            <div class="flex gap-2 sm:flex-col" onclick="event.stopPropagation()">
                                <button onclick="showEditForm('${ticket.id}')" class="flex-1 px-4 py-2 bg-blue-50 hover:bg-blue-100 text-blue-600 rounded-lg font-medium transition-colors text-sm">
                                    Edit
                                </button>
                                <button onclick="deleteTicket('${ticket.id}')" class="flex-1 px-4 py-2 bg-red-50 hover:bg-red-100 text-red-600 rounded-lg font-medium transition-colors text-sm">
                                    Delete
                                </button>
                            </div>
                        </div>
                    </div>
                `).join('');

                container.innerHTML = html;
            }

            function filterByDepartment(department) {
                if (department === '') {
                    // Show all tickets
                    displayTickets(allTickets);
                } else {
                    // Filter tickets by selected department
                    const filteredTickets = allTickets.filter(ticket => ticket.department === department);
                    displayTickets(filteredTickets);
                }
            }

            function logout() {
                localStorage.removeItem('token');
                window.location.href = '/login';
            }

            let currentEditTicketId = null;
            let currentDetailTicketId = null;
            let currentTickets = [];
            let allTickets = [];  // Store original full list for filtering

            function showDetailView(ticketId) {
                currentDetailTicketId = ticketId;
                const ticket = currentTickets.find(t => t.id === ticketId);
                
                if (!ticket) {
                    alert('Ticket not found');
                    return;
                }

                const getStatusColor = (status) => {
                    const normalizedStatus = (status || '').toUpperCase();
                    const colors = {
                        'OPEN': 'bg-blue-100 text-blue-800',
                        'IN_PROGRESS': 'bg-yellow-100 text-yellow-800',
                        'RESOLVED': 'bg-green-100 text-green-800',
                        'CLOSED': 'bg-gray-100 text-gray-800'
                    };
                    return colors[normalizedStatus] || 'bg-gray-100 text-gray-800';
                };

                const getPriorityColor = (priority) => {
                    const normalizedPriority = (priority || '').toUpperCase();
                    const colors = {
                        'LOW': 'bg-green-100 text-green-800',
                        'MEDIUM': 'bg-yellow-100 text-yellow-800',
                        'HIGH': 'bg-orange-100 text-orange-800',
                        'URGENT': 'bg-red-100 text-red-800'
                    };
                    return colors[normalizedPriority] || 'bg-gray-100 text-gray-800';
                };

                // Populate detail modal
                document.getElementById('detail_id').textContent = ticket.id.substring(0, 8).toUpperCase();
                document.getElementById('detail_title').textContent = ticket.title;
                document.getElementById('detail_description').textContent = ticket.description || 'No description provided';
                document.getElementById('detail_job_number').textContent = ticket.job_number || 'N/A';
                document.getElementById('detail_name').textContent = ticket.name || 'N/A';
                document.getElementById('detail_department').textContent = ticket.department || 'N/A';
                document.getElementById('detail_status').innerHTML = `<span class="px-3 py-1 inline-flex text-sm leading-5 font-semibold rounded-full ${getStatusColor(ticket.status)}">${ticket.status.replace(/_/g, ' ')}</span>`;
                document.getElementById('detail_priority').innerHTML = `<span class="px-3 py-1 inline-flex text-sm leading-5 font-semibold rounded-full ${getPriorityColor(ticket.priority)}">${ticket.priority}</span>`;
                document.getElementById('detail_created').textContent = new Date(ticket.created_at).toLocaleString();

                document.getElementById('detail-modal').classList.remove('hidden');
            }

            function hideDetailView() {
                document.getElementById('detail-modal').classList.add('hidden');
            }

            function goToTicket(ticketId) {
                window.location.href = `/ticket/${ticketId}`;
            }

            function showEditForm(ticketId) {
                currentEditTicketId = ticketId;
                const ticket = currentTickets.find(t => t.id === ticketId);
                
                if (!ticket) {
                    alert('Ticket not found');
                    return;
                }

                // Populate form with current values
                document.getElementById('edit_title').value = ticket.title;
                document.getElementById('edit_description').value = ticket.description;
                document.getElementById('edit_priority').value = ticket.priority;
                document.getElementById('edit_status').value = ticket.status;

                // Populate departments dropdown
                const departmentSelect = document.getElementById('edit_department');
                departmentSelect.innerHTML = '<option value="">Select Department</option>';
                departments.forEach(dept => {
                    const option = document.createElement('option');
                    option.value = dept;
                    option.textContent = dept;
                    departmentSelect.appendChild(option);
                });
                document.getElementById('edit_department').value = ticket.department || '';
                document.getElementById('edit_job_number').value = ticket.job_number || '';
                document.getElementById('edit_name').value = ticket.name || '';

                document.getElementById('edit-modal').classList.remove('hidden');
            }

            function hideEditForm() {
                document.getElementById('edit-modal').classList.add('hidden');
                document.getElementById('edit-form').reset();
                currentEditTicketId = null;
            }

            async function updateTicket(event) {
                event.preventDefault();
                const token = localStorage.getItem('token');
                
                const formData = {
                    title: document.getElementById('edit_title').value,
                    description: document.getElementById('edit_description').value,
                    priority: document.getElementById('edit_priority').value,
                    status: document.getElementById('edit_status').value,
                    job_number: document.getElementById('edit_job_number').value || null,
                    name: document.getElementById('edit_name').value || null,
                    department: document.getElementById('edit_department').value || null
                };

                try {
                    const response = await fetch(`/tickets/${currentEditTicketId}`, {
                        method: 'PUT',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(formData)
                    });

                    if (response.status === 401) {
                        alert('Session expired. Please login again.');
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    if (response.ok) {
                        alert('Ticket updated successfully!');
                        hideEditForm();
                        loadTickets();
                    } else {
                        const data = await response.json();
                        alert('Error: ' + (data.detail || JSON.stringify(data)));
                    }
                } catch (error) {
                    alert('Error updating ticket: ' + error.message);
                    console.error('Error:', error);
                }
            }

            async function deleteTicket(ticketId) {
                if (!confirm('Are you sure you want to delete this ticket?')) {
                    return;
                }

                const token = localStorage.getItem('token');
                
                try {
                    const response = await fetch(`/tickets/${ticketId}`, {
                        method: 'DELETE',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });

                    if (response.status === 401) {
                        alert('Session expired. Please login again.');
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    if (response.ok) {
                        alert('Ticket deleted successfully!');
                        loadTickets();
                    } else {
                        const data = await response.json();
                        alert('Error: ' + (data.detail || JSON.stringify(data)));
                    }
                } catch (error) {
                    alert('Error deleting ticket: ' + error.message);
                    console.error('Error:', error);
                }
            }

            function showCreateForm() {
                // If logged in as employee, auto-fill their info and hide/disable fields
                if (currentUser && currentUser.role === 'employee') {
                    const currentEmployee = allEmployees.find(emp => emp.id === currentUser.id);
                    if (currentEmployee) {
                        document.getElementById('job_number').value = currentEmployee.job_number;
                        document.getElementById('name').value = `${currentEmployee.first_name} ${currentEmployee.last_name}`;
                        document.getElementById('department').value = currentEmployee.department;
                        
                        // Make fields readonly for employees
                        document.getElementById('job_number').readOnly = true;
                        document.getElementById('name').readOnly = true;
                        document.getElementById('department').disabled = true;
                        
                        // Hide employee selector if it exists
                        const empSelectDiv = document.getElementById('employee_select_div');
                        if (empSelectDiv) empSelectDiv.style.display = 'none';
                    }
                } else {
                    // For HR/Admin, show employee selector
                    const employeeSelect = document.getElementById('employee_select');
                    if (employeeSelect) {
                        employeeSelect.innerHTML = '<option value="">Select Employee</option>';
                        allEmployees.forEach(emp => {
                            const option = document.createElement('option');
                            option.value = emp.id;
                            option.dataset.jobNumber = emp.job_number;
                            option.dataset.name = `${emp.first_name} ${emp.last_name}`;
                            option.dataset.department = emp.department;
                            option.textContent = `${emp.first_name} ${emp.last_name} (${emp.job_number})`;
                            employeeSelect.appendChild(option);
                        });
                    }
                }

                // Populate departments dropdown
                const departmentSelect = document.getElementById('department');
                departmentSelect.innerHTML = '<option value="">Select Department</option>';
                departments.forEach(dept => {
                    const option = document.createElement('option');
                    option.value = dept;
                    option.textContent = dept;
                    departmentSelect.appendChild(option);
                });
                document.getElementById('create-modal').classList.remove('hidden');
            }

            function onEmployeeSelected() {
                const employeeSelect = document.getElementById('employee_select');
                const selectedOption = employeeSelect.options[employeeSelect.selectedIndex];
                
                if (selectedOption.value) {
                    // Auto-fill the form fields
                    document.getElementById('job_number').value = selectedOption.dataset.jobNumber || '';
                    document.getElementById('name').value = selectedOption.dataset.name || '';
                    document.getElementById('department').value = selectedOption.dataset.department || '';
                } else {
                    // Clear fields if no employee selected
                    document.getElementById('job_number').value = '';
                    document.getElementById('name').value = '';
                    document.getElementById('department').value = '';
                }
            }

            function hideCreateForm() {
                document.getElementById('create-modal').classList.add('hidden');
                document.getElementById('create-form').reset();
            }

            async function createTicket(event) {
                event.preventDefault();
                const token = localStorage.getItem('token');
                
                // Disable submit button to prevent double submission
                const submitButton = event.target.querySelector('button[type="submit"]');
                if (submitButton) {
                    submitButton.disabled = true;
                    submitButton.textContent = 'Creating...';
                }
                
                // Get form values, but if user is an employee, use their own info
                let jobNumber = document.getElementById('job_number').value || null;
                let name = document.getElementById('name').value || null;
                let department = document.getElementById('department').value || null; // Department to HANDLE the issue

                // If current user is an employee, always use their info (but keep the handling department from form)
                if (currentUser && currentUser.role === 'employee') {
                    // Find the current user in the employees list
                    const currentEmployee = allEmployees.find(emp => emp.id === currentUser.id);
                    if (currentEmployee) {
                        jobNumber = currentEmployee.job_number;
                        name = `${currentEmployee.first_name} ${currentEmployee.last_name}`;
                        // Keep the department selected in the form (which is the handling department, not employee's department)
                    }
                }
                
                const formData = {
                    title: document.getElementById('title').value,
                    description: document.getElementById('description').value,
                    priority: document.getElementById('priority').value || 'medium',
                    job_number: jobNumber,
                    name: name,
                    department: department  // This is the HANDLING department
                };

                try {
                    const response = await fetch('/tickets/', {
                        method: 'POST',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(formData)
                    });

                    if (response.status === 401) {
                        alert('Session expired. Please login again.');
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    const data = await response.json();

                    if (response.ok) {
                        alert('Ticket created successfully!');
                        hideCreateForm();
                        loadTickets();
                    } else {
                        alert('Error: ' + (data.detail || JSON.stringify(data)));
                        // Re-enable button on error
                        if (submitButton) {
                            submitButton.disabled = false;
                            submitButton.textContent = 'Create Ticket';
                        }
                    }
                } catch (error) {
                    alert('Error creating ticket: ' + error.message);
                    console.error('Error:', error);
                    // Re-enable button on error
                    if (submitButton) {
                        submitButton.disabled = false;
                        submitButton.textContent = 'Create Ticket';
                    }
                }
            }
        </script>
    </head>
    <body>
        <!-- Navigation -->
        <nav class="sticky top-0 z-50 backdrop-filter backdrop-blur-xl bg-white/60 border-b border-gray-200/50">
            <div class="max-w-6xl mx-auto px-4 sm:px-6 py-3">
                <div class="flex items-center justify-between">
                    <div class="flex items-center gap-2">
                        <div class="w-8 h-8 rounded-lg bg-gray-900 flex items-center justify-center">
                            <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                            </svg>
                        </div>
                        <h1 class="text-lg font-semibold text-gray-900">HR Support</h1>
                    </div>
                    <div class="flex items-center gap-2">
                        <a href="/" class="text-sm text-gray-600 hover:text-gray-900 px-3 py-1.5 rounded-lg hover:bg-gray-100 transition-colors">Dashboard</a>
                        <button onclick="logout()" class="text-sm text-gray-600 hover:text-gray-900 px-3 py-1.5 rounded-lg hover:bg-gray-100 transition-colors">Logout</button>
                    </div>
                </div>
            </div>
        </nav>

        <!-- Main Content -->
        <main class="max-w-6xl mx-auto px-4 sm:px-6 py-6 sm:py-10">
            <!-- Header -->
            <div class="mb-8 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div>
                    <h2 class="text-4xl font-semibold text-gray-900 mb-2">Ticket Management</h2>
                    <p class="text-gray-500">View and manage all support tickets</p>
                </div>
                <button onclick="showCreateForm()" class="bg-gray-900 hover:bg-black text-white px-6 py-2.5 rounded-lg font-medium transition-colors whitespace-nowrap">
                    + Create Ticket
                </button>
            </div>

            <!-- Stats -->
            <div class="mb-6">
                <div class="text-sm text-gray-600">Total Tickets: <span id="ticket-count" class="font-semibold text-gray-900">-</span></div>
            </div>

            <!-- Department Filter -->
            <div class="mb-6">
                <select id="department-filter" class="px-4 py-2 border border-gray-300 rounded-lg bg-white text-gray-900 focus:outline-none focus:ring-2 focus:ring-gray-400 text-sm" onchange="filterByDepartment(this.value)">
                    <option value="">All Departments</option>
                    <option value="Human Resources">Human Resources</option>
                    <option value="Finance">Finance</option>
                    <option value="Information Technology">Information Technology</option>
                    <option value="Operations">Operations</option>
                    <option value="Sales">Sales</option>
                    <option value="Marketing">Marketing</option>
                    <option value="Customer Service">Customer Service</option>
                    <option value="Research & Development">Research & Development</option>
                    <option value="Legal">Legal</option>
                    <option value="Procurement">Procurement</option>
                </select>
            </div>

            <!-- Ticket List -->
            <div class="grid grid-cols-1 gap-4" id="ticket-list">
                <div class="text-center py-8 text-gray-400 text-sm">Loading...</div>
            </div>
                </div>
            </div>
        </main>

        <!-- Create Ticket Modal -->
        <div id="create-modal" class="hidden fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div class="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
                <div class="p-6 border-b border-gray-200 flex items-center justify-between sticky top-0 bg-white">
                    <h2 class="text-2xl font-bold text-gray-900">Create New Ticket</h2>
                    <button onclick="hideCreateForm()" class="text-gray-400 hover:text-gray-600">
                        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                        </svg>
                    </button>
                </div>
                
                <form id="create-form" onsubmit="createTicket(event)" class="p-6">
                    <!-- Employee Selector (for HR/Admin only) -->
                    <div id="employee_select_div" class="mb-6 pb-6 border-b border-gray-200">
                        <label class="block text-sm font-medium text-gray-700 mb-2">Select Employee *</label>
                        <select id="employee_select" onchange="onEmployeeSelected()" 
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            <option value="">Select Employee</option>
                        </select>
                        <p class="text-sm text-gray-500 mt-1">Select an employee to auto-fill their information</p>
                    </div>

                    <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6 pb-6 border-b border-gray-200">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Job Number</label>
                            <input type="text" id="job_number" 
                                placeholder="Enter job number"
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Name</label>
                            <input type="text" id="name" 
                                placeholder="Enter your name"
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Department (To Handle Issue) *</label>
                            <select id="department" required
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                                <option value="">Select Handling Department</option>
                                <option value="HR">HR</option>
                                <option value="Finance">Finance</option>
                                <option value="IT">IT</option>
                                <option value="Operations">Operations</option>
                                <option value="General">General</option>
                            </select>
                        </div>
                    </div>
                    
                    <div class="grid grid-cols-1 gap-6">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Title *</label>
                            <input type="text" id="title" required 
                                placeholder="Enter ticket title"
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Description *</label>
                            <textarea id="description" required 
                                placeholder="Describe the issue in detail"
                                rows="5"
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"></textarea>
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Priority *</label>
                            <select id="priority" required 
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                                <option value="low">Low</option>
                                <option value="medium" selected>Medium</option>
                                <option value="high">High</option>
                                <option value="urgent">Urgent</option>
                            </select>
                        </div>
                    </div>
                    
                    <div class="flex items-center justify-end space-x-3 mt-6 pt-6 border-t border-gray-200">
                        <button type="button" onclick="hideCreateForm()" 
                            class="px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors">
                            Cancel
                        </button>
                        <button type="submit" 
                            class="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors">
                            Create Ticket
                        </button>
                    </div>
                </form>
            </div>
        </div>

        <!-- Edit Ticket Modal -->
        <div id="edit-modal" class="hidden fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div class="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
                <div class="p-6 border-b border-gray-200 flex items-center justify-between sticky top-0 bg-white">
                    <h2 class="text-2xl font-bold text-gray-900">Edit Ticket</h2>
                    <button onclick="hideEditForm()" class="text-gray-400 hover:text-gray-600">
                        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                        </svg>
                    </button>
                </div>
                
                <form id="edit-form" onsubmit="updateTicket(event)" class="p-6">
                    <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6 pb-6 border-b border-gray-200">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Job Number</label>
                            <input type="text" id="edit_job_number" 
                                placeholder="Enter job number"
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Name</label>
                            <input type="text" id="edit_name" 
                                placeholder="Enter employee name"
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Department</label>
                            <select id="edit_department" 
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                                <option value="">Select Department</option>
                            </select>
                        </div>
                    </div>

                    <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Title *</label>
                            <input type="text" id="edit_title" required 
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Status</label>
                            <select id="edit_status" required
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                                <option value="open">Open</option>
                                <option value="in_progress">In Progress</option>
                                <option value="resolved">Resolved</option>
                                <option value="closed">Closed</option>
                            </select>
                        </div>
                    </div>

                    <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Priority</label>
                            <select id="edit_priority" required
                                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                                <option value="low">Low</option>
                                <option value="medium">Medium</option>
                                <option value="high">High</option>
                                <option value="urgent">Urgent</option>
                            </select>
                        </div>
                    </div>

                    <div class="mb-6">
                        <label class="block text-sm font-medium text-gray-700 mb-2">Description *</label>
                        <textarea id="edit_description" required rows="4"
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                            placeholder="Enter ticket description"></textarea>
                    </div>
                    
                    <div class="flex items-center justify-end space-x-3">
                        <button type="button" onclick="hideEditForm()" 
                            class="px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors">
                            Cancel
                        </button>
                        <button type="submit" 
                            class="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors">
                            Update Ticket
                        </button>
                    </div>
                </form>
            </div>
        </div>

        <!-- Ticket Detail Modal -->
        <div id="detail-modal" class="hidden fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div class="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
                <div class="p-6 border-b border-gray-200 flex items-center justify-between sticky top-0 bg-white">
                    <div>
                        <h2 class="text-2xl font-bold text-gray-900">Ticket Details</h2>
                        <p class="text-sm text-gray-500 mt-1">ID: <span id="detail_id"></span></p>
                    </div>
                    <button onclick="hideDetailView()" class="text-gray-400 hover:text-gray-600">
                        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                        </svg>
                    </button>
                </div>
                
                <div class="p-6 space-y-6">
                    <!-- Title -->
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Title</label>
                        <div class="text-lg font-semibold text-gray-900" id="detail_title"></div>
                    </div>

                    <!-- Full Description -->
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Description</label>
                        <div class="bg-gray-50 rounded-lg p-4 text-gray-700 whitespace-pre-wrap" id="detail_description"></div>
                    </div>

                    <!-- Employee Info -->
                    <div class="grid grid-cols-1 md:grid-cols-3 gap-4 p-4 bg-blue-50 rounded-lg">
                        <div>
                            <label class="text-xs font-medium text-gray-600 uppercase">Job Number</label>
                            <div class="text-sm font-semibold text-gray-900 mt-1" id="detail_job_number"></div>
                        </div>
                        <div>
                            <label class="text-xs font-medium text-gray-600 uppercase">Name</label>
                            <div class="text-sm font-semibold text-gray-900 mt-1" id="detail_name"></div>
                        </div>
                        <div>
                            <label class="text-xs font-medium text-gray-600 uppercase">Department</label>
                            <div class="text-sm font-semibold text-gray-900 mt-1" id="detail_department"></div>
                        </div>
                    </div>

                    <!-- Status and Priority -->
                    <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Status</label>
                            <div id="detail_status"></div>
                        </div>
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Priority</label>
                            <div id="detail_priority"></div>
                        </div>
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Created</label>
                            <div class="text-sm text-gray-900" id="detail_created"></div>
                        </div>
                    </div>

                    <!-- Action Buttons -->
                    <div class="flex items-center justify-end space-x-3 pt-6 border-t border-gray-200">
                        <button onclick="hideDetailView()" 
                            class="px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors">
                            Close
                        </button>
                        <button onclick="hideDetailView(); showEditForm(currentDetailTicketId)" 
                            class="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors">
                            Edit Ticket
                        </button>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/calls-page", response_class=HTMLResponse)
async def calls_page():
    """Recent calls page for HR/Admin"""
    html_content = r"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Recent Calls - HR Support System</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <style>
            body { background: #f5f5f7; }
            .apple-card {
                background: rgba(255, 255, 255, 0.8);
                border: 1px solid rgba(0, 0, 0, 0.05);
                backdrop-filter: blur(20px);
                transition: all 0.3s ease;
            }
            .apple-card:hover {
                background: rgba(255, 255, 255, 0.9);
                border-color: rgba(0, 0, 0, 0.1);
                box-shadow: 0 10px 40px rgba(0, 0, 0, 0.06);
            }
        </style>
        <script>
            let allCalls = [];
            let currentUser = null;

            window.addEventListener('DOMContentLoaded', function() {
                const token = localStorage.getItem('token');
                if (!token) {
                    alert('Please login first');
                    window.location.href = '/login';
                    return;
                }
                loadCurrentUser();
                loadCalls();
            });

            async function loadCurrentUser() {
                const token = localStorage.getItem('token');
                try {
                    const response = await fetch('/auth/me', {
                        method: 'GET',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });

                    if (response.ok) {
                        currentUser = await response.json();
                    }
                } catch (error) {
                    console.error('Error loading current user:', error);
                }
            }

            async function loadCalls() {
                const token = localStorage.getItem('token');
                const callerName = document.getElementById('search-caller').value;
                const startDate = document.getElementById('start-date').value;
                const endDate = document.getElementById('end-date').value;
                
                try {
                    let url = `/calls/?skip=0&limit=100`;
                    
                    if (callerName) url += `&caller_name=${encodeURIComponent(callerName)}`;
                    if (startDate) url += `&start_date=${startDate}T00:00:00`;
                    if (endDate) url += `&end_date=${endDate}T23:59:59`;
                    
                    const response = await fetch(url, {
                        method: 'GET',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });

                    if (response.status === 401) {
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    const data = await response.json();
                    allCalls = Array.isArray(data) ? data : [];
                    renderCalls();
                } catch (error) {
                    console.error('Error loading calls:', error);
                    document.getElementById('calls-table').innerHTML = '<tr><td colspan="6" class="px-6 py-4 text-center text-red-500">Error loading calls</td></tr>';
                }
            }

            function renderCalls() {
                const container = document.getElementById('calls-table');
                
                if (!allCalls || allCalls.length === 0) {
                    container.innerHTML = '<tr><td colspan="6" class="px-6 py-4 text-center text-gray-500">No calls found</td></tr>';
                    return;
                }

                container.innerHTML = allCalls.map(call => `
                    <tr class="hover:bg-gray-50">
                        <td class="px-6 py-4 text-sm text-gray-900">${call.caller_name}</td>
                        <td class="px-6 py-4 text-sm text-gray-900">${call.caller_job_number}</td>
                        <td class="px-6 py-4 text-sm text-gray-900">${new Date(call.call_timestamp).toLocaleString()}</td>
                        <td class="px-6 py-4 text-sm text-gray-900">${formatDuration(call.duration_seconds)}</td>
                        <td class="px-6 py-4 text-sm">
                            <span class="px-3 py-1 rounded-full text-xs font-medium ${call.ticket_id ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'}">
                                ${call.ticket_id ? '✓ Ticket Created' : 'No Ticket'}
                            </span>
                        </td>
                        <td class="px-6 py-4 text-sm text-right space-x-2">
                            <button onclick="showCallDetails('${call.id}')" class="text-blue-600 hover:text-blue-900 font-medium">View</button>
                            <button onclick="showEditCallForm('${call.id}')" class="text-orange-600 hover:text-orange-900 font-medium">Edit</button>
                            <button onclick="deleteCall('${call.id}')" class="text-red-600 hover:text-red-900 font-medium">Delete</button>
                        </td>
                    </tr>
                `).join('');
            }

            function formatDuration(seconds) {
                const mins = Math.floor(seconds / 60);
                const secs = seconds % 60;
                return `${mins}m ${secs}s`;
            }

            async function showCallDetails(callId) {
                const token = localStorage.getItem('token');
                try {
                    const response = await fetch(`/calls/${callId}`, {
                        method: 'GET',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });

                    if (response.ok) {
                        const call = await response.json();
                        displayCallModal(call);
                    }
                } catch (error) {
                    alert('Error loading call details: ' + error.message);
                }
            }

            function displayCallModal(call) {
                const modal = document.getElementById('detail-modal');
                document.getElementById('detail-caller-name').textContent = call.caller_name;
                document.getElementById('detail-caller-number').textContent = call.caller_job_number;
                document.getElementById('detail-timestamp').textContent = new Date(call.call_timestamp).toLocaleString();
                document.getElementById('detail-duration').textContent = formatDuration(call.duration_seconds);
                document.getElementById('detail-status').textContent = call.status.charAt(0).toUpperCase() + call.status.slice(1);
                document.getElementById('detail-transcript').textContent = call.transcript || 'No transcript available';
                
                if (call.recording_url) {
                    document.getElementById('detail-recording').innerHTML = `<a href="${call.recording_url}" target="_blank" class="text-blue-600 hover:underline">Listen to Recording</a>`;
                } else {
                    document.getElementById('detail-recording').innerHTML = '<span class="text-gray-500">No recording available</span>';
                }
                
                if (call.ticket_id) {
                    document.getElementById('detail-ticket').innerHTML = `<a href="/ticket/${call.ticket_id}" target="_blank" class="text-blue-600 hover:underline">View Ticket</a>`;
                } else {
                    document.getElementById('detail-ticket').innerHTML = '<span class="text-gray-500">No ticket associated</span>';
                }

                modal.classList.remove('hidden');
            }

            function closeModal() {
                document.getElementById('detail-modal').classList.add('hidden');
            }

            function showCreateCallForm() {
                document.getElementById('create-modal').classList.remove('hidden');
                document.getElementById('create-form').reset();
            }

            function closeCreateModal() {
                document.getElementById('create-modal').classList.add('hidden');
            }

            async function createCall(event) {
                event.preventDefault();
                const token = localStorage.getItem('token');
                
                const formData = {
                    caller_name: document.getElementById('create-caller-name').value,
                    caller_number: document.getElementById('create-caller-number').value,
                    duration_seconds: parseInt(document.getElementById('create-duration').value) || 0,
                    transcript: document.getElementById('create-transcript').value || null,
                    recording_url: document.getElementById('create-recording-url').value || null,
                    status: document.getElementById('create-status').value
                };

                try {
                    const response = await fetch('/calls/', {
                        method: 'POST',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(formData)
                    });

                    if (response.ok) {
                        alert('Call created successfully!');
                        closeCreateModal();
                        loadCalls();
                    } else {
                        alert('Error creating call: ' + (await response.json()).detail);
                    }
                } catch (error) {
                    alert('Error: ' + error.message);
                }
            }

            async function showEditCallForm(callId) {
                const token = localStorage.getItem('token');
                try {
                    const response = await fetch(`/calls/${callId}`, {
                        method: 'GET',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });

                    if (response.ok) {
                        const call = await response.json();
                        document.getElementById('edit-call-id').value = call.id;
                        document.getElementById('edit-caller-name').value = call.caller_name;
                        document.getElementById('edit-caller-number').value = call.caller_job_number;
                        document.getElementById('edit-duration').value = call.duration_seconds;
                        document.getElementById('edit-transcript').value = call.transcript || '';
                        document.getElementById('edit-recording-url').value = call.recording_url || '';
                        document.getElementById('edit-status').value = call.status;
                        document.getElementById('edit-modal').classList.remove('hidden');
                    }
                } catch (error) {
                    alert('Error loading call: ' + error.message);
                }
            }

            function closeEditModal() {
                document.getElementById('edit-modal').classList.add('hidden');
            }

            async function updateCall(event) {
                event.preventDefault();
                const token = localStorage.getItem('token');
                const callId = document.getElementById('edit-call-id').value;
                
                const formData = {
                    caller_name: document.getElementById('edit-caller-name').value,
                    caller_number: document.getElementById('edit-caller-number').value,
                    duration_seconds: parseInt(document.getElementById('edit-duration').value) || 0,
                    transcript: document.getElementById('edit-transcript').value || null,
                    recording_url: document.getElementById('edit-recording-url').value || null,
                    status: document.getElementById('edit-status').value
                };

                try {
                    const response = await fetch(`/calls/${callId}`, {
                        method: 'PUT',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(formData)
                    });

                    if (response.ok) {
                        alert('Call updated successfully!');
                        closeEditModal();
                        loadCalls();
                    } else {
                        alert('Error updating call: ' + (await response.json()).detail);
                    }
                } catch (error) {
                    alert('Error: ' + error.message);
                }
            }

            async function deleteCall(callId) {
                if (!confirm('Are you sure you want to delete this call?')) return;
                
                const token = localStorage.getItem('token');
                try {
                    const response = await fetch(`/calls/${callId}`, {
                        method: 'DELETE',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });

                    if (response.ok) {
                        alert('Call deleted successfully!');
                        loadCalls();
                    } else {
                        alert('Error deleting call');
                    }
                } catch (error) {
                    alert('Error: ' + error.message);
                }
            }

            function logout() {
                localStorage.removeItem('token');
                localStorage.removeItem('username');
                window.location.href = '/login';
            }
        </script>
    </head>
    <body class="bg-gradient-to-br from-blue-50 to-indigo-100 min-h-screen">
        <!-- Navigation -->
        <nav class="bg-white/90 border-b border-gray-200 sticky top-0 z-50">
            <div class="max-w-7xl mx-auto px-6 py-4">
                <div class="flex items-center justify-between">
                    <div class="flex items-center space-x-3">
                        <div class="w-8 h-8 bg-gradient-to-br from-blue-500 to-blue-600 rounded-xl flex items-center justify-center shadow-lg">
                            <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z"></path>
                            </svg>
                        </div>
                        <h1 class="text-xl font-bold text-gray-900">Recent Calls</h1>
                    </div>
                    <button onclick="logout()" class="px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors">
                        Logout
                    </button>
                </div>
            </div>
        </nav>

        <!-- Main Content -->
        <main class="max-w-7xl mx-auto px-6 py-8">
            <!-- Header -->
            <div class="mb-8">
                <h1 class="text-4xl font-bold text-gray-900 mb-2">Recent Calls</h1>
                <p class="text-gray-600">View all incoming calls and associated tickets</p>
            </div>

            <!-- Filters -->
            <div class="bg-white rounded-2xl shadow-lg p-6 mb-8">
                <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Search by Caller Name</label>
                        <input type="text" id="search-caller" placeholder="Enter caller name..."
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                    </div>
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Start Date</label>
                        <input type="date" id="start-date"
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                    </div>
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">End Date</label>
                        <input type="date" id="end-date"
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                    </div>
                </div>
                <button onclick="loadCalls()" class="mt-4 px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
                    🔍 Search
                </button>
                <button onclick="showCreateCallForm()" class="mt-4 ml-4 px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors">
                    + Create New Call
                </button>
            </div>

            <!-- Calls Table -->
            <div class="bg-white rounded-2xl shadow-lg overflow-hidden">
                <div class="overflow-x-auto">
                    <table class="min-w-full divide-y divide-gray-200">
                        <thead class="bg-gray-50">
                            <tr>
                                <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Caller Name</th>
                                <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Job Number</th>
                                <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Date/Time</th>
                                <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Duration</th>
                                <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                                <th scope="col" class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
                            </tr>
                        </thead>
                        <tbody id="calls-table" class="divide-y divide-gray-200">
                            <tr><td colspan="6" class="px-6 py-4 text-center text-gray-500">Loading calls...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </main>

        <!-- Call Details Modal -->
        <div id="detail-modal" class="hidden fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div class="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
                <div class="p-6 border-b border-gray-200 flex items-center justify-between sticky top-0 bg-white">
                    <h2 class="text-2xl font-bold text-gray-900">Call Details</h2>
                    <button onclick="closeModal()" class="text-gray-400 hover:text-gray-600">
                        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                        </svg>
                    </button>
                </div>
                
                <div class="p-6 space-y-6">
                    <div class="grid grid-cols-2 gap-6">
                        <div>
                            <label class="text-sm font-medium text-gray-500">Caller Name</label>
                            <p id="detail-caller-name" class="text-lg font-semibold text-gray-900">-</p>
                        </div>
                        <div>
                            <label class="text-sm font-medium text-gray-500">Job Number</label>
                            <p id="detail-caller-number" class="text-lg font-semibold text-gray-900">-</p>
                        </div>
                        <div>
                            <label class="text-sm font-medium text-gray-500">Date & Time</label>
                            <p id="detail-timestamp" class="text-lg font-semibold text-gray-900">-</p>
                        </div>
                        <div>
                            <label class="text-sm font-medium text-gray-500">Duration</label>
                            <p id="detail-duration" class="text-lg font-semibold text-gray-900">-</p>
                        </div>
                        <div>
                            <label class="text-sm font-medium text-gray-500">Status</label>
                            <p id="detail-status" class="text-lg font-semibold text-gray-900">-</p>
                        </div>
                        <div>
                            <label class="text-sm font-medium text-gray-500">Ticket</label>
                            <p id="detail-ticket" class="text-lg font-semibold text-gray-900">-</p>
                        </div>
                    </div>

                    <div>
                        <label class="text-sm font-medium text-gray-500">Recording</label>
                        <p id="detail-recording" class="text-gray-900">-</p>
                    </div>

                    <div>
                        <label class="text-sm font-medium text-gray-500 block mb-2">Transcript</label>
                        <div class="bg-gray-50 p-4 rounded-lg max-h-60 overflow-y-auto">
                            <p id="detail-transcript" class="text-gray-900 text-sm whitespace-pre-wrap">No transcript available</p>
                        </div>
                    </div>

                    <div class="flex gap-4 pt-6 border-t border-gray-200">
                        <button onclick="closeModal()" class="flex-1 px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors font-medium">
                            Close
                        </button>
                    </div>
                </div>
            </div>
        </div>

        <!-- Create Call Modal -->
        <div id="create-modal" class="hidden fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div class="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
                <div class="p-6 border-b border-gray-200 flex items-center justify-between sticky top-0 bg-white">
                    <h2 class="text-2xl font-bold text-gray-900">Create New Call</h2>
                    <button onclick="closeCreateModal()" class="text-gray-400 hover:text-gray-600">
                        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                        </svg>
                    </button>
                </div>
                
                <form id="create-form" onsubmit="createCall(event)" class="p-6 space-y-4">
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Caller Name *</label>
                        <input type="text" id="create-caller-name" required placeholder="Enter caller name"
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                    </div>
                    
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Job Number *</label>
                        <input type="text" id="create-caller-number" required placeholder="Enter job number"
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                    </div>
                    
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Duration (seconds)</label>
                        <input type="number" id="create-duration" placeholder="0" min="0"
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                    </div>
                    
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Status *</label>
                        <select id="create-status" required class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            <option value="completed">Completed</option>
                            <option value="incoming">Incoming</option>
                            <option value="answered">Answered</option>
                            <option value="missed">Missed</option>
                        </select>
                    </div>
                    
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Recording URL</label>
                        <input type="url" id="create-recording-url" placeholder="https://example.com/recording.wav"
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                    </div>
                    
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Transcript</label>
                        <textarea id="create-transcript" rows="4" placeholder="Call transcript..."
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"></textarea>
                    </div>

                    <div class="flex gap-4 pt-6 border-t border-gray-200">
                        <button type="button" onclick="closeCreateModal()" class="flex-1 px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors font-medium">
                            Cancel
                        </button>
                        <button type="submit" class="flex-1 px-6 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg transition-colors font-medium">
                            Create Call
                        </button>
                    </div>
                </form>
            </div>
        </div>

        <!-- Edit Call Modal -->
        <div id="edit-modal" class="hidden fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div class="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
                <div class="p-6 border-b border-gray-200 flex items-center justify-between sticky top-0 bg-white">
                    <h2 class="text-2xl font-bold text-gray-900">Edit Call</h2>
                    <button onclick="closeEditModal()" class="text-gray-400 hover:text-gray-600">
                        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                        </svg>
                    </button>
                </div>
                
                <form id="edit-form" onsubmit="updateCall(event)" class="p-6 space-y-4">
                    <input type="hidden" id="edit-call-id">
                    
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Caller Name *</label>
                        <input type="text" id="edit-caller-name" required placeholder="Enter caller name"
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                    </div>
                    
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Job Number *</label>
                        <input type="text" id="edit-caller-number" required placeholder="Enter job number"
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                    </div>
                    
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Duration (seconds)</label>
                        <input type="number" id="edit-duration" placeholder="0" min="0"
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                    </div>
                    
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Status *</label>
                        <select id="edit-status" required class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                            <option value="completed">Completed</option>
                            <option value="incoming">Incoming</option>
                            <option value="answered">Answered</option>
                            <option value="missed">Missed</option>
                        </select>
                    </div>
                    
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Recording URL</label>
                        <input type="url" id="edit-recording-url" placeholder="https://example.com/recording.wav"
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                    </div>
                    
                    <div>
                        <label class="block text-sm font-medium text-gray-700 mb-2">Transcript</label>
                        <textarea id="edit-transcript" rows="4" placeholder="Call transcript..."
                            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"></textarea>
                    </div>

                    <div class="flex gap-4 pt-6 border-t border-gray-200">
                        <button type="button" onclick="closeEditModal()" class="flex-1 px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors font-medium">
                            Cancel
                        </button>
                        <button type="submit" class="flex-1 px-6 py-2 bg-orange-600 hover:bg-orange-700 text-white rounded-lg transition-colors font-medium">
                            Update Call
                        </button>
                    </div>
                </form>
            </div>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/ticket/{ticket_id}", response_class=HTMLResponse)
async def ticket_detail_page(ticket_id: str):
    """Individual ticket detail page"""
    html_content = r"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Ticket Details</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <style>
            body {
                background: #f5f5f7;
            }
            .apple-card {
                background: rgba(255, 255, 255, 0.8);
                border: 1px solid rgba(0, 0, 0, 0.05);
                backdrop-filter: blur(20px);
                transition: all 0.3s ease;
            }
            .apple-card:hover {
                background: rgba(255, 255, 255, 0.9);
                border-color: rgba(0, 0, 0, 0.1);
            }
        </style>
    </head>
    <body>
        <!-- Navigation -->
        <nav class="sticky top-0 z-50 backdrop-filter backdrop-blur-xl bg-white/60 border-b border-gray-200/50">
            <div class="max-w-6xl mx-auto px-4 sm:px-6 py-3">
                <div class="flex items-center justify-between">
                    <div class="flex items-center gap-2">
                        <div class="w-8 h-8 rounded-lg bg-gray-900 flex items-center justify-center">
                            <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                            </svg>
                        </div>
                        <h1 class="text-lg font-semibold text-gray-900">HR Support</h1>
                    </div>
                    <div class="relative">
                        <button onclick="toggleMenu()" class="text-sm text-gray-600 hover:text-gray-900 px-3 py-1.5 rounded-lg hover:bg-gray-100 transition-colors">
                            Menu
                        </button>
                        <div id="menu-dropdown" class="hidden absolute right-0 mt-2 w-48 bg-white/95 backdrop-filter backdrop-blur-xl rounded-lg border border-gray-200/50 shadow-lg z-10">
                            <a href="/employees-page" class="flex items-center gap-3 px-4 py-3 text-sm text-gray-900 hover:bg-gray-50 border-b border-gray-100">
                                Manage Employees
                            </a>
                            <a href="/tickets-page" class="flex items-center gap-3 px-4 py-3 text-sm text-gray-900 hover:bg-gray-50 border-b border-gray-100">
                                View Tickets
                            </a>
                            <a href="/calls-page" class="flex items-center gap-3 px-4 py-3 text-sm text-gray-900 hover:bg-gray-50 border-b border-gray-100">
                                Recent Calls
                            </a>
                            <a href="/docs" class="flex items-center gap-3 px-4 py-3 text-sm text-gray-900 hover:bg-gray-50 border-b border-gray-100">
                                API Docs
                            </a>
                            <a href="/health" class="flex items-center gap-3 px-4 py-3 text-sm text-gray-900 hover:bg-gray-50 border-b border-gray-100">
                                System Health
                            </a>
                            <button onclick="logout()" class="w-full text-left flex items-center gap-3 px-4 py-3 text-sm text-red-600 hover:bg-red-50 transition-colors">
                                Logout
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </nav>

        <!-- Main Content -->
        <main class="max-w-4xl mx-auto px-4 sm:px-6 py-6 sm:py-10">
            <!-- Back Button -->
            <a href="/tickets-page" class="inline-flex items-center gap-2 text-blue-600 hover:text-blue-700 mb-6 transition-colors">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"></path>
                </svg>
                Back to Tickets
            </a>

            <!-- Ticket Details Card -->
            <div class="apple-card rounded-2xl p-8 border mb-6">
                <div id="loading" class="text-center py-12">
                    <div class="text-gray-400">Loading ticket details...</div>
                </div>
                <div id="ticket-content" class="hidden">
                    <!-- Header -->
                    <div class="mb-8 pb-6 border-b border-gray-200">
                        <div class="flex items-start justify-between gap-4 mb-4">
                            <div>
                                <h1 id="ticket-title" class="text-3xl font-semibold text-gray-900 mb-2"></h1>
                                <p id="ticket-id" class="text-sm text-gray-500"></p>
                            </div>
                            <div class="flex gap-2">
                                <span id="ticket-status" class="px-3 py-1.5 text-sm font-medium rounded-full"></span>
                                <span id="ticket-priority" class="px-3 py-1.5 text-sm font-medium rounded-full"></span>
                            </div>
                        </div>
                    </div>

                    <!-- Description -->
                    <div class="mb-8">
                        <h2 class="text-lg font-semibold text-gray-900 mb-3">Description</h2>
                        <p id="ticket-description" class="text-gray-600 leading-relaxed whitespace-pre-wrap"></p>
                    </div>

                    <!-- Details Grid -->
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-8 mb-8 pb-6 border-b border-gray-200">
                        <div>
                            <h3 class="text-sm font-semibold text-gray-700 mb-3">Employee Information</h3>
                            <div class="space-y-3">
                                <div>
                                    <p class="text-xs text-gray-500 uppercase tracking-wide">Name</p>
                                    <p id="ticket-name" class="text-gray-900 font-medium"></p>
                                </div>
                                <div>
                                    <p class="text-xs text-gray-500 uppercase tracking-wide">Job Number</p>
                                    <p id="ticket-job-number" class="text-gray-900 font-medium"></p>
                                </div>
                                <div>
                                    <p class="text-xs text-gray-500 uppercase tracking-wide">Department</p>
                                    <p id="ticket-department" class="text-gray-900 font-medium"></p>
                                </div>
                            </div>
                        </div>

                        <div>
                            <h3 class="text-sm font-semibold text-gray-700 mb-3">Ticket Information</h3>
                            <div class="space-y-3">
                                <div>
                                    <p class="text-xs text-gray-500 uppercase tracking-wide">Created</p>
                                    <p id="ticket-created" class="text-gray-900 font-medium"></p>
                                </div>
                                <div>
                                    <p class="text-xs text-gray-500 uppercase tracking-wide">Updated</p>
                                    <p id="ticket-updated" class="text-gray-900 font-medium"></p>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Action Buttons -->
                    <div class="flex gap-3">
                        <button onclick="editTicket()" class="px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors">
                            Edit Ticket
                        </button>
                        <button onclick="confirmDelete()" class="px-6 py-3 bg-red-600 hover:bg-red-700 text-white rounded-lg font-medium transition-colors">
                            Delete Ticket
                        </button>
                        <a href="/tickets-page" class="px-6 py-3 bg-gray-200 hover:bg-gray-300 text-gray-900 rounded-lg font-medium transition-colors">
                            Back
                        </a>
                    </div>
                </div>
            </div>

            <!-- Logs Section -->
            <div class="apple-card rounded-2xl p-8 border">
                <h2 class="text-2xl font-semibold text-gray-900 mb-6">Ticket Logs</h2>

                <!-- Add Log Form -->
                <div class="mb-8 pb-6 border-b border-gray-200">
                    <h3 class="text-lg font-semibold text-gray-900 mb-4">Add Log Entry</h3>
                    <form id="logForm" onsubmit="addLog(event)" class="space-y-4">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Log Message</label>
                            <textarea id="logMessage" placeholder="Enter status update or notes..." rows="3" required
                                class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"></textarea>
                        </div>
                        <div class="flex gap-3">
                            <button type="submit" class="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors">
                                Add Log
                            </button>
                            <button type="reset" class="px-6 py-2 bg-gray-200 hover:bg-gray-300 text-gray-900 rounded-lg font-medium transition-colors">
                                Clear
                            </button>
                        </div>
                    </form>
                </div>

                <!-- Logs List -->
                <div>
                    <h3 class="text-lg font-semibold text-gray-900 mb-4">Activity History</h3>
                    <div id="logs-container" class="space-y-4">
                        <div class="text-center py-8 text-gray-400">
                            Loading logs...
                        </div>
                    </div>
                </div>
            </div>
        </main>

        <script>
            const ticketId = """ + f"'{ticket_id}'" + r""";
            let currentTicket = null;

            function toggleMenu() {
                const menu = document.getElementById('menu-dropdown');
                menu.classList.toggle('hidden');
            }

            document.addEventListener('click', function(event) {
                const menu = document.getElementById('menu-dropdown');
                const button = event.target.closest('button');
                if (!menu.contains(event.target) && !button?.onclick?.toString().includes('toggleMenu')) {
                    menu.classList.add('hidden');
                }
            });

            function logout() {
                localStorage.removeItem('token');
                window.location.href = '/login';
            }

            async function loadTicketDetails() {
                const token = localStorage.getItem('token');
                if (!token) {
                    window.location.href = '/login';
                    return;
                }

                try {
                    const response = await fetch(`/tickets/${ticketId}`, {
                        method: 'GET',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });

                    if (response.status === 401) {
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    if (!response.ok) {
                        throw new Error('Failed to load ticket');
                    }

                    currentTicket = await response.json();
                    displayTicketDetails();
                } catch (error) {
                    console.error('Error:', error);
                    document.getElementById('loading').classList.add('hidden');
                    document.getElementById('error').classList.remove('hidden');
                }
            }

            function getStatusColor(status) {
                const normalizedStatus = (status || '').toUpperCase().replace(/ /g, '_');
                const colors = {
                    'OPEN': 'bg-blue-50 text-blue-600',
                    'IN_PROGRESS': 'bg-yellow-50 text-yellow-600',
                    'RESOLVED': 'bg-green-50 text-green-600',
                    'CLOSED': 'bg-gray-50 text-gray-600'
                };
                return colors[normalizedStatus] || 'bg-gray-50 text-gray-600';
            }

            function getPriorityColor(priority) {
                const normalizedPriority = (priority || '').toUpperCase();
                const colors = {
                    'LOW': 'bg-green-50 text-green-600',
                    'MEDIUM': 'bg-yellow-50 text-yellow-600',
                    'HIGH': 'bg-orange-50 text-orange-600',
                    'URGENT': 'bg-red-50 text-red-600'
                };
                return colors[normalizedPriority] || 'bg-gray-50 text-gray-600';
            }

            function displayTicketDetails() {
                document.getElementById('loading').classList.add('hidden');
                document.getElementById('ticket-content').classList.remove('hidden');

                document.getElementById('ticket-title').textContent = currentTicket.title;
                document.getElementById('ticket-id').textContent = `Ticket ID: ${currentTicket.id.substring(0, 8).toUpperCase()}`;
                document.getElementById('ticket-description').textContent = currentTicket.description || 'No description provided';
                document.getElementById('ticket-name').textContent = currentTicket.name || 'N/A';
                document.getElementById('ticket-job-number').textContent = currentTicket.job_number || 'N/A';
                document.getElementById('ticket-department').textContent = currentTicket.department || 'N/A';
                document.getElementById('ticket-created').textContent = new Date(currentTicket.created_at).toLocaleString();
                document.getElementById('ticket-updated').textContent = new Date(currentTicket.updated_at).toLocaleString();

                const statusEl = document.getElementById('ticket-status');
                statusEl.textContent = currentTicket.status.replace(/_/g, ' ').toUpperCase();
                statusEl.className = `px-3 py-1.5 text-sm font-medium rounded-full ${getStatusColor(currentTicket.status)}`;

                const priorityEl = document.getElementById('ticket-priority');
                priorityEl.textContent = currentTicket.priority.toUpperCase();
                priorityEl.className = `px-3 py-1.5 text-sm font-medium rounded-full ${getPriorityColor(currentTicket.priority)}`;
            }

            function editTicket() {
                // Redirect to tickets page with edit modal
                sessionStorage.setItem('editTicketId', ticketId);
                window.location.href = '/tickets-page';
            }

            function confirmDelete() {
                if (confirm('Are you sure you want to delete this ticket?')) {
                    deleteTicket();
                }
            }

            async function deleteTicket() {
                const token = localStorage.getItem('token');
                
                try {
                    const response = await fetch(`/tickets/${ticketId}`, {
                        method: 'DELETE',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });

                    if (response.status === 401) {
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    if (response.ok) {
                        alert('Ticket deleted successfully!');
                        window.location.href = '/tickets-page';
                    } else {
                        const data = await response.json();
                        alert('Error: ' + (data.detail || 'Failed to delete'));
                    }
                } catch (error) {
                    alert('Error: ' + error.message);
                }
            }

            // Load ticket details on page load
            window.addEventListener('DOMContentLoaded', function() {
                loadTicketDetails();
                loadLogs();
            });

            async function loadLogs() {
                const token = localStorage.getItem('token');
                if (!token) return;

                try {
                    const response = await fetch(`/tickets/${ticketId}/logs`, {
                        method: 'GET',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });

                    if (response.status === 401) {
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    if (response.ok) {
                        const data = await response.json();
                        displayLogs(data.logs || []);
                    } else {
                        displayLogs([]);
                    }
                } catch (error) {
                    console.error('Error loading logs:', error);
                    document.getElementById('logs-container').innerHTML = '<div class="text-center py-8 text-gray-400">No logs found</div>';
                }
            }

            function displayLogs(logs) {
                const container = document.getElementById('logs-container');
                
                if (!logs || logs.length === 0) {
                    container.innerHTML = '<div class="text-center py-8 text-gray-400">No activity yet</div>';
                    return;
                }

                const html = logs.sort((a, b) => new Date(b.created_at) - new Date(a.created_at)).map(log => `
                    <div class="bg-gray-50 rounded-lg p-4 border border-gray-200">
                        <div class="flex items-start justify-between mb-2">
                            <div>
                                <p class="text-sm font-semibold text-gray-900">${log.user_name || 'System'}</p>
                                <p class="text-xs text-gray-500">${new Date(log.created_at).toLocaleString()}</p>
                            </div>
                        </div>
                        <p class="text-sm text-gray-700 whitespace-pre-wrap">${log.message}</p>
                    </div>
                `).join('');

                container.innerHTML = html;
            }

            async function addLog(event) {
                event.preventDefault();
                const token = localStorage.getItem('token');
                const message = document.getElementById('logMessage').value.trim();

                if (!message) {
                    alert('Please enter a log message');
                    return;
                }

                try {
                    const response = await fetch(`/tickets/${ticketId}/logs`, {
                        method: 'POST',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify({ message: message })
                    });

                    if (response.status === 401) {
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }

                    if (response.ok) {
                        document.getElementById('logMessage').value = '';
                        loadLogs();
                    } else {
                        const data = await response.json();
                        alert('Error: ' + (data.detail || 'Failed to add log'));
                    }
                } catch (error) {
                    alert('Error: ' + error.message);
                }
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/", response_class=HTMLResponse)
async def root():
    """Dashboard page with employee and ticket sections"""
    html_content = r"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>HR Support Dashboard</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <style>
            body {
                background: #f5f5f7;
            }
            .apple-card {
                background: rgba(255, 255, 255, 0.8);
                border: 1px solid rgba(0, 0, 0, 0.05);
                backdrop-filter: blur(20px);
                transition: all 0.3s ease;
            }
            .apple-card:hover {
                background: rgba(255, 255, 255, 0.9);
                border-color: rgba(0, 0, 0, 0.1);
                box-shadow: 0 10px 40px rgba(0, 0, 0, 0.06);
            }
            .stat-box {
                background: rgba(255, 255, 255, 0.5);
                border: 1px solid rgba(0, 0, 0, 0.05);
                transition: all 0.3s ease;
            }
            .stat-box:hover {
                background: rgba(255, 255, 255, 0.8);
            }
            .list-item {
                background: rgba(255, 255, 255, 0.4);
                border: 1px solid rgba(0, 0, 0, 0.03);
                transition: all 0.2s ease;
            }
            .list-item:hover {
                background: rgba(255, 255, 255, 0.7);
                border-color: rgba(0, 0, 0, 0.08);
            }
            h1 { letter-spacing: -0.02em; }
            h2 { letter-spacing: -0.01em; }
        </style>
        <script>
            window.addEventListener('DOMContentLoaded', function() {
                const token = localStorage.getItem('token');
                if (!token) {
                    window.location.href = '/login';
                    return;
                }
                loadEmployeeData();
                loadTicketData();
            });
            
            async function loadEmployeeData() {
                const token = localStorage.getItem('token');
                if (!token) return;
                
                try {
                    const response = await fetch('/employees/?skip=0&limit=5', {
                        method: 'GET',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });
                    
                    if (response.status === 401) {
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }
                    
                    if (!response.ok) throw new Error('Failed to load');
                    
                    const data = await response.json();
                    const employees = data.employees || [];
                    
                    document.getElementById('total-employees').textContent = employees.length;
                    const activeEmployees = employees.filter(e => e.is_active === true).length;
                    document.getElementById('active-employees').textContent = activeEmployees;
                    
                    const employeeList = document.getElementById('employee-list');
                    if (employees.length === 0) {
                        employeeList.innerHTML = `<div class="text-center py-8 text-gray-400 text-sm">No employees yet</div>`;
                    } else {
                        employeeList.innerHTML = employees.map(emp => `
                            <div class="list-item rounded-xl p-3 mb-2">
                                <div class="flex items-center justify-between">
                                    <div class="flex-1">
                                        <p class="text-sm font-medium text-gray-900">${emp.first_name} ${emp.last_name}</p>
                                        <p class="text-xs text-gray-500">${emp.job_number || 'N/A'}</p>
                                    </div>
                                    <span class="text-xs px-2.5 py-1 rounded-full ${emp.is_active ? 'text-green-600 bg-green-50' : 'text-gray-400 bg-gray-50'}">${emp.is_active ? 'Active' : 'Inactive'}</span>
                                </div>
                            </div>
                        `).join('');
                    }
                } catch (error) {
                    document.getElementById('employee-list').innerHTML = `<div class="text-red-500 text-xs p-3">Failed to load employees</div>`;
                }
            }
            
            async function loadTicketData() {
                const token = localStorage.getItem('token');
                if (!token) return;
                
                try {
                    const response = await fetch('/tickets/?skip=0&limit=5', {
                        method: 'GET',
                        headers: {
                            'Authorization': `Bearer ${token}`,
                            'Content-Type': 'application/json'
                        }
                    });
                    
                    if (response.status === 401) {
                        localStorage.removeItem('token');
                        window.location.href = '/login';
                        return;
                    }
                    
                    if (!response.ok) throw new Error(`HTTP ${response.status}`);
                    
                    const data = await response.json();
                    const tickets = data.tickets || [];
                    
                    const open = tickets.filter(t => t.status === 'open').length;
                    const inProgress = tickets.filter(t => t.status === 'in_progress').length;
                    
                    // Set stats only if elements exist
                    const openEl = document.getElementById('open-tickets');
                    const inProgressEl = document.getElementById('inprogress-tickets');
                    
                    if (openEl) openEl.textContent = open;
                    if (inProgressEl) inProgressEl.textContent = inProgress;
                    
                    const ticketList = document.getElementById('ticket-list');
                    if (!ticketList) return;
                    
                    if (tickets.length === 0) {
                        ticketList.innerHTML = `<div class="text-center py-8 text-gray-400 text-sm">No tickets yet</div>`;
                    } else {
                        ticketList.innerHTML = tickets.map(ticket => `
                            <div class="list-item rounded-xl p-3 mb-2">
                                <div class="flex items-center justify-between">
                                    <div class="flex-1">
                                        <p class="text-sm font-medium text-gray-900">${ticket.title}</p>
                                        <p class="text-xs text-gray-500">${ticket.name || 'Unknown'}</p>
                                    </div>
                                    <div class="flex gap-1.5">
                                        <span class="text-xs px-2 py-1 rounded-full ${
                                            ticket.status === 'open' ? 'bg-blue-50 text-blue-600' :
                                            ticket.status === 'in_progress' ? 'bg-yellow-50 text-yellow-600' :
                                            'bg-green-50 text-green-600'
                                        }">${ticket.status}</span>
                                    </div>
                                </div>
                            </div>
                        `).join('');
                    }
                } catch (error) {
                    console.error('Error loading tickets:', error);
                    const ticketList = document.getElementById('ticket-list');
                    if (ticketList) {
                        ticketList.innerHTML = `<div class="text-red-500 text-xs p-3">Failed to load tickets</div>`;
                    }
                }
            }
        </script>
    </head>
    <body>
        <!-- Navigation -->
        <nav class="sticky top-0 z-50 backdrop-filter backdrop-blur-xl bg-white/60 border-b border-gray-200/50">
            <div class="max-w-6xl mx-auto px-4 sm:px-6 py-3">
                <div class="flex items-center justify-between">
                    <div class="flex items-center gap-2">
                        <div class="w-8 h-8 rounded-lg bg-gray-900 flex items-center justify-center">
                            <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                            </svg>
                        </div>
                        <h1 class="text-lg font-semibold text-gray-900">HR Support</h1>
                    </div>
                    <!-- Menu Button with Quick Actions -->
                    <div class="relative">
                        <button onclick="toggleMenu()" class="text-sm text-gray-600 hover:text-gray-900 px-3 py-1.5 rounded-lg hover:bg-gray-100 transition-colors">
                            Menu
                        </button>
                        <div id="menu-dropdown" class="hidden absolute right-0 mt-2 w-48 bg-white/95 backdrop-filter backdrop-blur-xl rounded-lg border border-gray-200/50 shadow-lg z-10">
                            <a href="/employees-page" class="flex items-center gap-3 px-4 py-3 text-sm text-gray-900 hover:bg-gray-50 border-b border-gray-100">
                                Manage Employees
                            </a>
                            <a href="/tickets-page" class="flex items-center gap-3 px-4 py-3 text-sm text-gray-900 hover:bg-gray-50 border-b border-gray-100">
                                View Tickets
                            </a>
                            <a href="/docs" class="flex items-center gap-3 px-4 py-3 text-sm text-gray-900 hover:bg-gray-50 border-b border-gray-100">
                                API Docs
                            </a>
                            <a href="/health" class="flex items-center gap-3 px-4 py-3 text-sm text-gray-900 hover:bg-gray-50 border-b border-gray-100">
                                System Health
                            </a>
                            <button onclick="logout()" class="w-full text-left flex items-center gap-3 px-4 py-3 text-sm text-red-600 hover:bg-red-50 transition-colors">
                                Logout
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </nav>
        <script>
            function toggleMenu() {
                const menu = document.getElementById('menu-dropdown');
                menu.classList.toggle('hidden');
            }
            
            // Close menu when clicking outside
            document.addEventListener('click', function(event) {
                const menu = document.getElementById('menu-dropdown');
                const button = event.target.closest('button');
                if (!menu.contains(event.target) && !button?.onclick?.toString().includes('toggleMenu')) {
                    menu.classList.add('hidden');
                }
            });
            
            function logout() {
                localStorage.removeItem('token');
                window.location.href = '/login';
            }
        </script>

        <!-- Main Content -->
        <main class="max-w-6xl mx-auto px-4 sm:px-6 py-6 sm:py-10">
            <!-- Header -->
            <div class="mb-10">
                <h2 class="text-4xl font-semibold text-gray-900 mb-2">Dashboard</h2>
                <p class="text-gray-500">Overview of employees and support tickets</p>
            </div>

            <!-- Stats Grid -->
            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
                <div class="stat-box rounded-2xl p-5 border">
                    <div class="text-3xl font-semibold text-gray-900" id="total-employees">-</div>
                    <div class="text-sm text-gray-500 mt-1">Total Employees</div>
                </div>
                <div class="stat-box rounded-2xl p-5 border">
                    <div class="text-3xl font-semibold text-gray-900" id="active-employees">-</div>
                    <div class="text-sm text-gray-500 mt-1">Active Now</div>
                </div>
                <div class="stat-box rounded-2xl p-5 border">
                    <div class="text-3xl font-semibold text-gray-900" id="open-tickets">-</div>
                    <div class="text-sm text-gray-500 mt-1">Open Tickets</div>
                </div>
                <div class="stat-box rounded-2xl p-5 border">
                    <div class="text-3xl font-semibold text-gray-900" id="inprogress-tickets">-</div>
                    <div class="text-sm text-gray-500 mt-1">In Progress</div>
                </div>
            </div>

            <!-- Content Grid -->
            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <!-- Employees Section -->
                <div class="apple-card rounded-2xl p-6 border">
                    <div class="flex items-center justify-between mb-5">
                        <h3 class="text-lg font-semibold text-gray-900">Recent Employees</h3>
                        <a href="/employees-page" class="text-sm text-gray-600 hover:text-gray-900 transition-colors">View all →</a>
                    </div>
                    <div id="employee-list">
                        <div class="text-center py-8 text-gray-400 text-sm">Loading...</div>
                    </div>
                </div>

                <!-- Tickets Section -->
                <div class="apple-card rounded-2xl p-6 border">
                    <div class="flex items-center justify-between mb-5">
                        <h3 class="text-lg font-semibold text-gray-900">Recent Tickets</h3>
                        <a href="/tickets-page" class="text-sm text-gray-600 hover:text-gray-900 transition-colors">View all →</a>
                    </div>
                    <div id="ticket-list">
                        <div class="text-center py-8 text-gray-400 text-sm">Loading...</div>
                    </div>
                </div>
            </div>


        </main>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/login", response_class=HTMLResponse)
async def login_page():
    """Login page"""
    html_content = r"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
        <title>HR Support System - Login</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <style>
            body {
                background: #f5f5f7;
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            }

            .login-container {
                max-width: 500px;
                background: rgba(255, 255, 255, 0.8);
                backdrop-filter: blur(20px);
                border: 1px solid rgba(0, 0, 0, 0.05);
                border-radius: 32px;
                padding: 56px 48px;
                box-shadow: 0 10px 40px rgba(0, 0, 0, 0.06);
            }

            .logo-section {
                text-align: center;
                margin-bottom: 40px;
            }

            .logo-icon {
                width: 80px;
                height: 80px;
                margin: 0 auto 20px;
                background: rgba(0, 0, 0, 0.9);
                border-radius: 16px;
                display: flex;
                align-items: center;
                justify-content: center;
            }

            .logo-icon svg {
                width: 32px;
                height: 32px;
                color: white;
            }

            h1 {
                font-size: 36px;
                font-weight: 600;
                color: #111827;
                margin-bottom: 8px;
                letter-spacing: -0.01em;
            }

            .subtitle {
                font-size: 16px;
                color: #6b7280;
            }

            form {
                margin-bottom: 24px;
            }

            .input-field {
                margin-bottom: 16px;
            }

            input[type="text"],
            input[type="password"] {
                width: 100%;
                padding: 14px 18px;
                border: 1px solid rgba(0, 0, 0, 0.08);
                border-radius: 12px;
                font-size: 16px;
                color: #111827;
                background: rgba(255, 255, 255, 0.5);
                transition: all 0.2s ease;
            }

            input[type="text"]:focus,
            input[type="password"]:focus {
                outline: none;
                background: rgba(255, 255, 255, 0.8);
                border-color: rgba(0, 0, 0, 0.15);
            }

            input::placeholder {
                color: #9ca3af;
            }

            .error-message {
                display: none;
                padding: 11px 14px;
                background-color: rgba(220, 38, 38, 0.08);
                color: #991b1b;
                border-radius: 12px;
                font-size: 13px;
                margin-bottom: 16px;
                border: 1px solid rgba(220, 38, 38, 0.15);
            }

            .success-message {
                display: none;
                padding: 11px 14px;
                background-color: rgba(34, 197, 94, 0.08);
                color: #166534;
                border-radius: 12px;
                font-size: 13px;
                margin-bottom: 16px;
                border: 1px solid rgba(34, 197, 94, 0.15);
            }

            .btn-login {
                width: 100%;
                padding: 14px 18px;
                background: #111827;
                color: white;
                border: none;
                border-radius: 12px;
                font-size: 16px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.2s ease;
            }

            .btn-login:hover {
                background: #1f2937;
            }

            .btn-login:active {
                background: #111827;
            }

            .footer-links {
                text-align: center;
            }

            .footer-links a {
                font-size: 14px;
                color: #6b7280;
                text-decoration: none;
                transition: color 0.2s ease;
            }

            .footer-links a:hover {
                color: #111827;
            }

            @media (max-width: 480px) {
                body {
                    padding: 16px;
                }

                .login-container {
                    padding: 40px 28px;
                }

                h1 {
                    font-size: 28px;
                }
            }
        </style>
    </head>
    <body class="flex items-center justify-center min-h-screen p-4">
        <div class="login-container">
            <!-- Logo Section -->
            <div class="logo-section">
                <div class="logo-icon">
                    <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                    </svg>
                </div>
                <h1>HR Support</h1>
                <p class="subtitle">Sign in to your account</p>
            </div>

            <!-- Login Form -->
            <form id="loginForm" onsubmit="handleLogin(event)">
                <div id="errorMsg" class="error-message"></div>
                <div id="successMsg" class="success-message"></div>

                <div class="input-field">
                    <input type="text" id="username" placeholder="Username" required autocomplete="username">
                </div>
                <div class="input-field">
                    <input type="password" id="password" placeholder="Password" required autocomplete="current-password">
                </div>

                <button type="submit" class="btn-login">Sign In</button>
            </form>

            <!-- Footer Links -->
            <div class="footer-links">
                <a href="/docs" target="_blank">Documentation</a>
            </div>
        </div>

        <script>
            async function handleLogin(event) {
                event.preventDefault();
                const username = document.getElementById('username').value;
                const password = document.getElementById('password').value;
                const errorMsg = document.getElementById('errorMsg');
                const successMsg = document.getElementById('successMsg');

                errorMsg.style.display = 'none';
                successMsg.style.display = 'none';

                try {
                    const response = await fetch('/auth/login', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/x-www-form-urlencoded',
                        },
                        body: new URLSearchParams({
                            username: username,
                            password: password
                        })
                    });

                    const data = await response.json();

                    if (response.ok) {
                        successMsg.textContent = '✓ Login successful! Redirecting...';
                        successMsg.style.display = 'block';
                        
                        // Store token
                        localStorage.setItem('token', data.access_token);
                        localStorage.setItem('username', username);
                        
                        // Get user info to check role
                        const userResponse = await fetch('/auth/me', {
                            method: 'GET',
                            headers: {
                                'Authorization': `Bearer ${data.access_token}`,
                                'Content-Type': 'application/json'
                            }
                        });
                        
                        if (userResponse.ok) {
                            const userData = await userResponse.json();
                            
                            // Redirect based on role
                            setTimeout(() => {
                                if (userData.role === 'employee') {
                                    // Employees go directly to their personal ticket page
                                    window.location.href = '/employee-tickets-page';
                                } else {
                                    // HR/Admin go to dashboard
                                    window.location.href = '/';
                                }
                            }, 1500);
                        } else {
                            // Fallback to dashboard if role check fails
                            setTimeout(() => {
                                window.location.href = '/';
                            }, 1500);
                        }
                    } else {
                        errorMsg.textContent = '✗ ' + (data.detail || 'Login failed');
                        errorMsg.style.display = 'block';
                    }
                } catch (error) {
                    errorMsg.textContent = '✗ Error: ' + error.message;
                    errorMsg.style.display = 'block';
                }
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/health")
async def health_check():
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "service": "HR Support Ticket System"
    }

@app.get("/health/detailed")
async def detailed_health_check():
    """Detailed health check with database connectivity"""
    from app.database import SessionLocal
    from sqlalchemy import text

    try:
        # Test database connection
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()

        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": time.time(),
            "service": "HR Support Ticket System"
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "database": "disconnected",
                "error": str(e),
                "timestamp": time.time()
            }
        )

@app.get("/metrics")
async def prometheus_metrics():
    """Prometheus metrics endpoint"""
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    """Favicon endpoint"""
    # Return a simple transparent 16x16 favicon
    # This is a minimal 16x16 transparent PNG favicon
    favicon_data = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x10\x00\x00\x00\x10\x08\x06\x00\x00\x00\x1f\xf3\xff\x1d\x00\x00\x00\x01sRGB\x00\xae\xce\x1c\xe9\x00\x00\x00\x04gAMA\x00\x00\xb1\x8f\x0b\xfca\x05\x00\x00\x00\tpHYs\x00\x00\x0e\xc3\x00\x00\x0e\xc3\x01\xc7o\xa8d\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00\x00\x01\x00\x01\x00\x18\xdd\x8d\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
    return Response(content=favicon_data, media_type="image/x-icon")
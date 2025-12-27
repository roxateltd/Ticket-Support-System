// Dashboard page logic
let currentPage = 1;
const pageSize = 10;
let currentFilters = {};
let currentUserDepartmentId = null;

// DOM Elements
const ticketsTableBody = document.getElementById('ticketsTableBody');
const loadingIndicator = document.getElementById('loadingIndicator');
const errorMessage = document.getElementById('errorMessage');
const paginationInfo = document.getElementById('paginationInfo');
const prevBtn = document.getElementById('prevBtn');
const nextBtn = document.getElementById('nextBtn');
const pageInfo = document.getElementById('pageInfo');
const searchInput = document.getElementById('searchInput');
const statusFilter = document.getElementById('statusFilter');
const departmentFilter = document.getElementById('departmentFilter');
const priorityFilter = document.getElementById('priorityFilter');
const resetFilters = document.getElementById('resetFilters');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    // Get current user's department from localStorage
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    currentUserDepartmentId = user.department_id;
    
    // Display user info
    if (user.username) {
        const userInfo = document.querySelector('.user-info');
        if (userInfo) {
            userInfo.innerHTML = `<span>👤 ${user.username} (${user.role})</span>`;
        }
    }
    
    loadTickets();
    attachEventListeners();
});

// Attach event listeners
function attachEventListeners() {
    prevBtn.addEventListener('click', () => {
        if (currentPage > 1) {
            currentPage--;
            loadTickets();
        }
    });

    nextBtn.addEventListener('click', () => {
        currentPage++;
        loadTickets();
    });

    searchInput.addEventListener('change', () => {
        currentPage = 1;
        loadTickets();
    });

    statusFilter.addEventListener('change', () => {
        currentPage = 1;
        loadTickets();
    });

    departmentFilter.addEventListener('change', () => {
        currentPage = 1;
        loadTickets();
    });

    priorityFilter.addEventListener('change', () => {
        currentPage = 1;
        loadTickets();
    });

    resetFilters.addEventListener('click', () => {
        searchInput.value = '';
        statusFilter.value = '';
        departmentFilter.value = '';
        priorityFilter.value = '';
        currentPage = 1;
        loadTickets();
    });
}

// Load tickets from API
async function loadTickets() {
    try {
        loadingIndicator.style.display = 'flex';
        errorMessage.style.display = 'none';

        // Build query parameters
        const params = new URLSearchParams();
        params.append('skip', (currentPage - 1) * pageSize);
        params.append('limit', pageSize);

        // Don't filter by department - show all tickets
        // if (currentUserDepartmentId) {
        //     params.append('user_department', currentUserDepartmentId);
        // }

        if (searchInput.value) {
            params.append('search', searchInput.value);
        }
        if (statusFilter.value) {
            params.append('status', statusFilter.value);
        }
        if (departmentFilter.value) {
            params.append('department', departmentFilter.value);
        }
        if (priorityFilter.value) {
            params.append('priority', priorityFilter.value);
        }

        const url = `${API.API_BASE_URL}/tickets?${params}`;
        console.log('Fetching from URL:', url);
        
        const response = await fetch(url, {
            method: 'GET',
            headers: API.getHeaders(),
        });

        await API.handleError(response);
        const data = await response.json();
        
        console.log('API Response:', data);
        console.log('Tickets array:', data.tickets);
        console.log('Tickets count:', data.tickets ? data.tickets.length : 0);

        displayTickets(data.tickets);
        updatePagination(data.total, data.page, data.page_size);

        loadingIndicator.style.display = 'none';
    } catch (error) {
        console.error('Error loading tickets:', error);
        errorMessage.textContent = `Error loading tickets: ${error.message}`;
        errorMessage.style.display = 'block';
        loadingIndicator.style.display = 'none';
        ticketsTableBody.innerHTML = '<tr><td colspan="9" class="text-center">Error loading tickets</td></tr>';
    }
}

// Display tickets in table
function displayTickets(tickets) {
    if (tickets.length === 0) {
        ticketsTableBody.innerHTML = '<tr><td colspan="9" class="text-center">No tickets found</td></tr>';
        return;
    }

    ticketsTableBody.innerHTML = tickets.map(ticket => `
        <tr>
            <td><strong>#${ticket.id}</strong></td>
            <td>${ticket.title}</td>
            <td>${ticket.customer_name}</td>
            <td>${ticket.phone_number}</td>
            <td>${ticket.department}</td>
            <td><span class="priority-badge ${API.getPriorityClass(ticket.priority)}">${ticket.priority}</span></td>
            <td><span class="status-badge ${API.getStatusClass(ticket.status)}">${ticket.status}</span></td>
            <td>${API.formatDate(ticket.created_at)}</td>
            <td>
                <div class="action-buttons">
                    <a href="/edit-ticket/${ticket.id}" class="btn btn-primary" style="padding: 0.5rem 0.75rem; font-size: 0.85rem;">Edit</a>
                    <button onclick="viewTicket(${ticket.id})" class="btn btn-secondary" style="padding: 0.5rem 0.75rem; font-size: 0.85rem;">View</button>
                </div>
            </td>
        </tr>
    `).join('');
}

// Update pagination controls
function updatePagination(total, page, pageSize) {
    const totalPages = Math.ceil(total / pageSize);
    
    paginationInfo.textContent = `Showing ${Math.min((page - 1) * pageSize + 1, total)} to ${Math.min(page * pageSize, total)} of ${total} tickets`;
    pageInfo.textContent = `Page ${page} of ${totalPages}`;
    
    prevBtn.disabled = page === 1;
    nextBtn.disabled = page >= totalPages;
}

// View ticket details
async function viewTicket(ticketId) {
    // Navigate to the view ticket page
    window.location.href = `/view-ticket/${ticketId}`;
}

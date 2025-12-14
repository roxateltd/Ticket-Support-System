// Edit ticket page logic

// DOM Elements
const editTicketForm = document.getElementById('editTicketForm');
const errorMessage = document.getElementById('errorMessage');
const successMessage = document.getElementById('successMessage');
const loadingIndicator = document.getElementById('loadingIndicator');
const submitBtn = document.getElementById('submitBtn');
const deleteBtn = document.getElementById('deleteBtn');
const ticketInfo = document.getElementById('ticketInfo');

// Form fields
const ticketId = document.getElementById('ticketId');
const customerName = document.getElementById('customerName');
const phoneNumber = document.getElementById('phoneNumber');
const createdAt = document.getElementById('createdAt');
const title = document.getElementById('title');
const description = document.getElementById('description');
const status = document.getElementById('status');
const priority = document.getElementById('priority');
const department = document.getElementById('department');

let currentTicket = null;
let originalStatus = null;  // Track original status to avoid unnecessary transitions

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    const pathArray = window.location.pathname.split('/');
    const tId = pathArray[pathArray.length - 1];
    
    if (tId && tId !== 'edit-ticket') {
        loadTicket(parseInt(tId));
    }

    editTicketForm.addEventListener('submit', handleFormSubmit);
    deleteBtn.addEventListener('click', handleDeleteTicket);
});

// Load ticket details
async function loadTicket(tId) {
    try {
        loadingIndicator.style.display = 'flex';
        errorMessage.style.display = 'none';

        const response = await fetch(`${API.API_BASE_URL}/tickets/${tId}`, {
            method: 'GET',
            headers: API.getHeaders(),
        });

        await API.handleError(response);
        currentTicket = await response.json();

        // Populate form
        populateForm(currentTicket);

        loadingIndicator.style.display = 'none';
        editTicketForm.style.display = 'flex';

    } catch (error) {
        console.error('Error loading ticket:', error);
        errorMessage.textContent = `Error loading ticket: ${error.message}`;
        errorMessage.style.display = 'block';
        loadingIndicator.style.display = 'none';
    }
}

// Populate form with ticket data
function populateForm(ticket) {
    ticketId.value = `#${ticket.id}`;
    customerName.value = ticket.customer_name;
    phoneNumber.value = ticket.phone_number;
    createdAt.value = API.formatDate(ticket.created_at);
    title.value = ticket.title;
    description.value = ticket.description;
    status.value = ticket.status;
    originalStatus = ticket.status;  // Store original status
    priority.value = ticket.priority;
    department.value = ticket.department;

    ticketInfo.textContent = `Ticket #${ticket.id} - ${ticket.title}`;
    
    // Disable status dropdown for closed tickets (best practice)
    if (ticket.status === 'Closed') {
        status.disabled = true;
        status.title = 'Closed tickets cannot change status';
    }
}

// Handle form submission
async function handleFormSubmit(event) {
    event.preventDefault();

    // Reset messages
    errorMessage.style.display = 'none';
    successMessage.style.display = 'none';

    // Validate form
    if (!validateForm()) {
        return;
    }

    // Prepare data - only include status if it has changed
    const formData = {
        title: title.value.trim(),
        description: description.value.trim(),
        priority: priority.value
    };
    
    // Only include status if it has actually changed AND status field is not disabled
    console.log('Status field disabled:', status.disabled);
    console.log('Current status value:', status.value);
    console.log('Original status:', originalStatus);
    console.log('Status changed:', status.value !== originalStatus);
    
    if (!status.disabled && status.value !== originalStatus) {
        console.log('Adding status to formData');
        formData.status = status.value;
    }
    
    console.log('Form data being sent:', formData);

    try {
        submitBtn.disabled = true;
        submitBtn.textContent = 'Updating...';

        const response = await fetch(`${API.API_BASE_URL}/tickets/${currentTicket.id}`, {
            method: 'PUT',
            headers: API.getHeaders(),
            body: JSON.stringify(formData)
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Error updating ticket');
        }

        const data = await response.json();
        currentTicket = data;

        // Show success message
        successMessage.textContent = `✓ Ticket #${data.id} updated successfully!`;
        successMessage.style.display = 'block';

        // Update form with new data
        populateForm(data);

        submitBtn.disabled = false;
        submitBtn.textContent = 'Update Ticket';

    } catch (error) {
        console.error('Error updating ticket:', error);
        errorMessage.textContent = `✗ Error: ${error.message}`;
        errorMessage.style.display = 'block';
        submitBtn.disabled = false;
        submitBtn.textContent = 'Update Ticket';
    }
}

// Handle delete ticket
async function handleDeleteTicket() {
    if (!confirm('Are you sure you want to close this ticket? This action cannot be undone.')) {
        return;
    }

    try {
        deleteBtn.disabled = true;
        deleteBtn.textContent = 'Closing...';

        const response = await fetch(`${API.API_BASE_URL}/tickets/${currentTicket.id}`, {
            method: 'DELETE',
            headers: API.getHeaders(),
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Error closing ticket');
        }

        // Show success message
        successMessage.textContent = `✓ Ticket closed successfully! Redirecting...`;
        successMessage.style.display = 'block';

        // Redirect after 2 seconds
        setTimeout(() => {
            window.location.href = '/';
        }, 2000);

    } catch (error) {
        console.error('Error deleting ticket:', error);
        errorMessage.textContent = `✗ Error: ${error.message}`;
        errorMessage.style.display = 'block';
        deleteBtn.disabled = false;
        deleteBtn.textContent = 'Close Ticket';
    }
}

// Validate form
function validateForm() {
    let isValid = true;

    // Clear previous errors
    document.querySelectorAll('.form-error').forEach(el => {
        el.classList.remove('show');
        el.textContent = '';
    });

    // Validate title
    if (title.value.trim().length < 5) {
        showFieldError('titleError', 'Title must be at least 5 characters');
        isValid = false;
    }

    // Validate description
    if (description.value.trim().length < 10) {
        showFieldError('descriptionError', 'Description must be at least 10 characters');
        isValid = false;
    }

    // Validate status only if it's not disabled (not a closed ticket)
    if (!status.disabled && !status.value) {
        showFieldError('statusError', 'Please select a status');
        isValid = false;
    }

    // Validate priority
    if (!priority.value) {
        showFieldError('priorityError', 'Please select a priority');
        isValid = false;
    }

    return isValid;
}

// Show field error
function showFieldError(fieldId, message) {
    const errorEl = document.getElementById(fieldId);
    if (errorEl) {
        errorEl.textContent = message;
        errorEl.classList.add('show');
    }
}

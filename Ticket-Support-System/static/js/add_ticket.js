// Add ticket page logic

// DOM Elements
const ticketForm = document.getElementById('ticketForm');
const errorMessage = document.getElementById('errorMessage');
const successMessage = document.getElementById('successMessage');
const submitBtn = document.getElementById('submitBtn');

// Form fields
const customerName = document.getElementById('customerName');
const phoneNumber = document.getElementById('phoneNumber');
const email = document.getElementById('email');
const department = document.getElementById('department');
const title = document.getElementById('title');
const description = document.getElementById('description');
const priority = document.getElementById('priority');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    ticketForm.addEventListener('submit', handleFormSubmit);
});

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

    // Prepare data
    const formData = {
        customer_name: customerName.value.trim(),
        phone_number: phoneNumber.value.trim(),
        email: email.value.trim() || null,
        department: department.value,
        title: title.value.trim(),
        description: description.value.trim(),
        priority: priority.value
    };

    try {
        submitBtn.disabled = true;
        submitBtn.textContent = 'Creating...';

        const response = await fetch(`${API.API_BASE_URL}/tickets`, {
            method: 'POST',
            headers: API.getHeaders(),
            body: JSON.stringify(formData)
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Error creating ticket');
        }

        const data = await response.json();

        // Show success message
        successMessage.textContent = `✓ Ticket #${data.id} created successfully! Redirecting...`;
        successMessage.style.display = 'block';

        // Reset form
        ticketForm.reset();

        // Redirect after 2 seconds
        setTimeout(() => {
            window.location.href = '/';
        }, 2000);

    } catch (error) {
        console.error('Error creating ticket:', error);
        errorMessage.textContent = `✗ Error: ${error.message}`;
        errorMessage.style.display = 'block';
        submitBtn.disabled = false;
        submitBtn.textContent = 'Create Ticket';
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

    // Validate customer name
    if (customerName.value.trim().length < 2) {
        showFieldError('customerNameError', 'Customer name must be at least 2 characters');
        isValid = false;
    }

    // Validate phone number
    if (!API.isValidPhoneNumber(phoneNumber.value)) {
        showFieldError('phoneNumberError', 'Please enter a valid phone number (at least 10 digits)');
        isValid = false;
    }

    // Validate email if provided
    if (email.value.trim() && !API.isValidEmail(email.value)) {
        showFieldError('emailError', 'Please enter a valid email address');
        isValid = false;
    }

    // Validate department
    if (!department.value) {
        showFieldError('departmentError', 'Please select a department');
        isValid = false;
    }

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

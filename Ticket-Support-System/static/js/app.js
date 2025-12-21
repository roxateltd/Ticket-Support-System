// API Configuration and utilities
const API = {
    API_BASE_URL: 'http://localhost:8000/api',
    
    getHeaders: () => ({
        'Content-Type': 'application/json',
    }),
    
    handleError: async function(response) {
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
            throw new Error(errorData.detail || `Error: ${response.statusText}`);
        }
        return response;
    },
    
    isValidEmail: (email) => {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    },
    
    isValidPhoneNumber: (phone) => {
        const phoneRegex = /^[0-9\-\+\(\)\s]+$/;
        return phoneRegex.test(phone) && phone.replace(/\D/g, '').length >= 10;
    },
    
    showNotification: (message, type = 'info', duration = 3000) => {
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.textContent = message;
        
        let container = document.querySelector('.notification-container');
        if (!container) {
            container = document.createElement('div');
            container.className = 'notification-container';
            document.body.appendChild(container);
        }
        
        container.appendChild(notification);
        
        setTimeout(() => {
            notification.remove();
        }, duration);
    },
    
    formatDate: (dateString) => {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    },
    
    getStatusClass: (status) => {
        const statusMap = {
            'Open': 'status-open',
            'In Progress': 'status-in-progress',
            'Resolved': 'status-resolved',
            'Closed': 'status-closed'
        };
        return statusMap[status] || 'status-open';
    },
    
    getPriorityClass: (priority) => {
        const priorityMap = {
            'Low': 'priority-low',
            'Medium': 'priority-medium',
            'High': 'priority-high',
            'Urgent': 'priority-urgent'
        };
        return priorityMap[priority] || 'priority-medium';
    }
};

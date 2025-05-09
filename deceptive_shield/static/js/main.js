// Main JavaScript file for DeceptiveShield
document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
    
    // Handle fake admin panel interactions
    setupFakeAdminInteractions();
});

// Setup interactions for the fake admin panel
function setupFakeAdminInteractions() {
    // Get all non-link buttons in the fake admin panel
    const fakeButtons = document.querySelectorAll('.fake-admin-page button:not([data-bs-toggle])');
    
    // Add click event listeners
    fakeButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            // Prevent default action if it's a submit button
            e.preventDefault();
            
            // Show loading spinner
            const originalContent = this.innerHTML;
            this.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Processing...';
            
            // Simulate processing delay
            setTimeout(() => {
                // Restore original content
                this.innerHTML = originalContent;
                
                // Show fake response
                showFakeResponse(this);
            }, 1500);
        });
    });
    
    // Handle form submissions in fake admin
    const fakeForms = document.querySelectorAll('.fake-admin-page form');
    fakeForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            // Prevent actual form submission
            e.preventDefault();
            
            // Find the submit button
            const submitButton = form.querySelector('button[type="submit"]');
            if (submitButton) {
                // Show loading spinner
                const originalContent = submitButton.innerHTML;
                submitButton.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Processing...';
                
                // Simulate processing delay
                setTimeout(() => {
                    // Restore original content
                    submitButton.innerHTML = originalContent;
                    
                    // Show fake response
                    showFakeResponse(submitButton);
                }, 1500);
            }
        });
    });
}

// Show fake response for admin panel actions
function showFakeResponse(element) {
    let message = 'Operation completed successfully.';
    let type = 'success';
    
    // Customize message based on button text or context
    const buttonText = element.textContent.trim().toLowerCase();
    
    if (buttonText.includes('delete') || buttonText.includes('remove')) {
        message = 'Item deleted successfully.';
    } else if (buttonText.includes('add') || buttonText.includes('create')) {
        message = 'Item created successfully.';
    } else if (buttonText.includes('update') || buttonText.includes('edit') || buttonText.includes('save')) {
        message = 'Changes saved successfully.';
    } else if (buttonText.includes('export')) {
        message = 'Export completed. File ready for download.';
    } else if (buttonText.includes('refresh')) {
        message = 'Data refreshed successfully.';
    }
    
    // Create alert element
    const alertElement = document.createElement('div');
    alertElement.className = `alert alert-${type} alert-dismissible fade show mt-3`;
    alertElement.role = 'alert';
    alertElement.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    // Find a suitable container to insert the alert
    let container = element.closest('.card-body');
    if (!container) {
        container = element.closest('.container') || element.closest('.container-fluid');
    }
    
    if (container) {
        // Insert at the top of the container
        container.insertBefore(alertElement, container.firstChild);
        
        // Auto-dismiss after 3 seconds
        setTimeout(() => {
            alertElement.remove();
        }, 3000);
    }
}

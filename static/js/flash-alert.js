/**
 * Flash Alert Handler
 * Auto-dismiss alerts after 5 seconds
 */

document.addEventListener('DOMContentLoaded', function() {
    const alerts = document.querySelectorAll('.flash-alert');
    
    alerts.forEach(function(alert) {
        // Auto dismiss after 5 seconds
        setTimeout(function() {
            dismissAlert(alert);
        }, 5000);
        
        // Close button handler
        const closeBtn = alert.querySelector('.flash-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', function() {
                dismissAlert(alert);
            });
        }
    });
});

function dismissAlert(alert) {
    alert.classList.add('fade-out');
    setTimeout(function() {
        alert.remove();
    }, 300);
}

/**
 * Welcome Alert Pop-up
 * Menampilkan alert pop-up di pojok kanan atas saat login
 * Auto-dismiss setelah 5 detik
 */

document.addEventListener('DOMContentLoaded', function() {
    const body = document.body;
    const showWelcome = body.getAttribute('data-show-welcome');
    const userRole = body.getAttribute('data-user-role');
    
    if (showWelcome === 'true') {
        showWelcomeAlert(userRole);
        
        // Clear welcome flag
        fetch('/clear-welcome-flag', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
    }
});

function showWelcomeAlert(role) {
    // Get user name from navbar
    const navUserSpan = document.querySelector('.nav-user span');
    const userName = navUserSpan ? navUserSpan.textContent.trim() : 'User';
    
    // Role display names
    const roleNames = {
        'admin': 'Administrator',
        'petugas': 'Petugas Parkir',
        'owner': 'Owner'
    };
    
    const roleName = roleNames[role] || role;
    
    // Role icons
    const roleIcons = {
        'admin': '👨‍💼',
        'petugas': '👮',
        'owner': '👔'
    };
    
    const roleIcon = roleIcons[role] || '👤';
    
    // Role messages
    const roleMessages = {
        'admin': 'Selamat bekerja! Kelola sistem parkir dengan bijak.',
        'petugas': 'Selamat bekerja! Berikan pelayanan terbaik untuk customer.',
        'owner': 'Selamat datang! Pantau performa bisnis parkir Anda.'
    };
    
    const message = roleMessages[role] || 'Selamat datang di sistem parkir!';
    
    // Create alert popup
    const alertPopup = document.createElement('div');
    alertPopup.className = `welcome-alert-popup ${role}`;
    alertPopup.innerHTML = `
        <button class="welcome-alert-close" onclick="closeWelcomeAlert()">&times;</button>
        <div class="welcome-alert-header">
            <div class="welcome-alert-icon">${roleIcon}</div>
            <div class="welcome-alert-content">
                <div class="welcome-alert-title">Selamat Datang!</div>
                <div class="welcome-alert-subtitle">Login berhasil</div>
            </div>
        </div>
        <div class="welcome-alert-body">
            <div class="welcome-alert-name">${userName}</div>
            <div class="welcome-alert-role">${roleName}</div>
            <div class="welcome-alert-message">${message}</div>
        </div>
        <div class="welcome-alert-progress">
            <div class="welcome-alert-progress-bar"></div>
        </div>
    `;
    
    document.body.appendChild(alertPopup);
    
    // Auto close after 5 seconds
    setTimeout(function() {
        closeWelcomeAlert();
    }, 5000);
}

function closeWelcomeAlert() {
    const alertPopup = document.querySelector('.welcome-alert-popup');
    
    if (alertPopup) {
        alertPopup.classList.add('fade-out');
        
        setTimeout(function() {
            if (alertPopup.parentNode) {
                alertPopup.parentNode.removeChild(alertPopup);
            }
        }, 300);
    }
}

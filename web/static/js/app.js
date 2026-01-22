/* JavaScript application for PST Backup System */

let authToken = null;
let currentUser = null;

// Initialize app on page load
document.addEventListener('DOMContentLoaded', function() {
    authToken = localStorage.getItem('authToken');
    
    if (!authToken) {
        window.location.href = '/login';
        return;
    }
    
    loadCurrentUser();
    loadDashboardData();
    
    // Refresh data every 30 seconds
    setInterval(loadDashboardData, 30000);
});

// Load current user info
function loadCurrentUser() {
    fetch('/api/auth/me', {
        headers: {
            'Authorization': `Bearer ${authToken}`
        }
    })
    .then(response => {
        if (response.status === 401) {
            logout();
        }
        return response.json();
    })
    .then(data => {
        currentUser = data;
        document.getElementById('username').textContent = data.username;
    })
    .catch(error => console.error('Error loading user:', error));
}

// Load dashboard data
function loadDashboardData() {
    Promise.all([
        loadStatistics(),
        loadPendingTasks(),
        loadFailedBackups()
    ]);
}

// Load statistics
function loadStatistics() {
    fetch('/api/reports/statistics', {
        headers: {
            'Authorization': `Bearer ${authToken}`
        }
    })
    .then(response => response.json())
    .then(data => {
        document.getElementById('stat-active-devices').textContent = data.active_devices;
        document.getElementById('stat-successful').textContent = data.successful_backups;
        document.getElementById('stat-failed').textContent = data.failed_backups;
        document.getElementById('stat-success-rate').textContent = data.success_rate.toFixed(1) + '%';
    })
    .catch(error => console.error('Error loading statistics:', error));
}

// Load pending tasks
function loadPendingTasks() {
    fetch('/api/reports/pending-tasks', {
        headers: {
            'Authorization': `Bearer ${authToken}`
        }
    })
    .then(response => response.json())
    .then(tasks => {
        let html = '';
        
        if (tasks.length === 0) {
            html = '<p class="text-muted">No hay tareas pendientes</p>';
        } else {
            tasks.forEach(task => {
                const statusClass = `status-${task.status}`;
                const date = new Date(task.scheduled_for).toLocaleString('es-ES');
                
                html += `
                    <div class="list-group-item">
                        <div class="d-flex justify-content-between align-items-center">
                            <div>
                                <h6 class="mb-1">${task.device_name}</h6>
                                <small class="text-muted">${date}</small>
                                <small class="text-muted d-block">Intento: ${task.attempt_count}/${task.max_attempts}</small>
                            </div>
                            <span class="badge bg-warning ${statusClass}">${task.status}</span>
                        </div>
                    </div>
                `;
            });
        }
        
        document.getElementById('pending-tasks-list').innerHTML = html;
    })
    .catch(error => console.error('Error loading pending tasks:', error));
}

// Load failed backups
function loadFailedBackups() {
    fetch('/api/reports/failed-backups?days=7', {
        headers: {
            'Authorization': `Bearer ${authToken}`
        }
    })
    .then(response => response.json())
    .then(backups => {
        let html = '';
        
        if (backups.length === 0) {
            html = '<p class="text-muted">No hay backups fallidos en los últimos 7 días</p>';
        } else {
            backups.forEach(backup => {
                const date = new Date(backup.created_at).toLocaleString('es-ES');
                
                html += `
                    <div class="list-group-item">
                        <div class="d-flex justify-content-between align-items-center">
                            <div>
                                <h6 class="mb-1">${backup.device_name}</h6>
                                <small class="text-muted">${date}</small>
                                <small class="text-danger d-block">${backup.error_message}</small>
                            </div>
                            <button class="btn btn-sm btn-warning" onclick="retryBackup(${backup.id})">
                                <i class="fas fa-redo"></i> Reintentar
                            </button>
                        </div>
                    </div>
                `;
            });
        }
        
        document.getElementById('failed-backups-list').innerHTML = html;
    })
    .catch(error => console.error('Error loading failed backups:', error));
}

// Retry backup
function retryBackup(taskId) {
    if (confirm('¿Estás seguro de que deseas reintentar este backup?')) {
        fetch(`/api/tasks/${taskId}/retry`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`,
                'Content-Type': 'application/json'
            }
        })
        .then(response => {
            if (response.ok) {
                alert('Backup rescheduled for retry');
                loadDashboardData();
            } else {
                alert('Error retrying backup');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Error retrying backup');
        });
    }
}

// Logout
function logout() {
    localStorage.removeItem('authToken');
    window.location.href = '/login';
}

let currentPage = 1;
let totalPages = 1;

// Load dashboard stats
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const stats = await response.json();
        
        document.getElementById('stat-total').textContent = stats.total_alerts;
        document.getElementById('stat-open').textContent = stats.open_alerts;
        document.getElementById('stat-closed').textContent = stats.closed_alerts;
        document.getElementById('stat-risk').textContent = stats.avg_risk_score.toFixed(2);
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Load alerts
async function loadAlerts() {
    const status = document.getElementById('filter-status').value;
    const type = document.getElementById('filter-type').value;
    
    try {
        const params = new URLSearchParams({
            status: status || '',
            type: type || '',
            page: currentPage,
            per_page: 20
        });
        
        const response = await fetch(`/api/alerts?${params}`);
        const data = await response.json();
        
        currentPage = data.page;
        totalPages = data.total_pages;
        
        renderAlerts(data.alerts);
        updatePagination();
    } catch (error) {
        console.error('Error loading alerts:', error);
        document.getElementById('alerts-tbody').innerHTML = 
            '<tr><td colspan="8" class="loading">Error loading alerts</td></tr>';
    }
}

function renderAlerts(alerts) {
    const tbody = document.getElementById('alerts-tbody');
    
    if (alerts.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="loading">No alerts found</td></tr>';
        return;
    }
    
    tbody.innerHTML = alerts.map(alert => {
        const riskClass = alert.risk_score >= 0.7 ? 'risk-high' : 
                         alert.risk_score >= 0.4 ? 'risk-medium' : 'risk-low';
        
        return `
            <tr>
                <td>${alert.alert_id}</td>
                <td>${alert.customer_name || alert.customer_id}</td>
                <td><span class="badge">${alert.alert_type}</span></td>
                <td title="${alert.reason}">${alert.reason}</td>
                <td><span class="risk-score ${riskClass}">${alert.risk_score.toFixed(2)}</span></td>
                <td>${new Date(alert.created_at).toLocaleDateString()}</td>
                <td>${alert.status}</td>
                <td>
                    <a href="/alert/${alert.alert_id}" class="btn btn-primary" style="padding: 5px 10px; font-size: 12px;">View</a>
                    ${alert.status === 'OPEN' ? 
                        `<button onclick="closeAlert('${alert.alert_id}')" class="btn btn-danger" style="padding: 5px 10px; font-size: 12px;">Close</button>` : 
                        ''}
                </td>
            </tr>
        `;
    }).join('');
}

function updatePagination() {
    document.getElementById('page-info').textContent = `Page ${currentPage} of ${totalPages}`;
    document.getElementById('btn-prev').disabled = currentPage === 1;
    document.getElementById('btn-next').disabled = currentPage >= totalPages;
}

function changePage(delta) {
    const newPage = currentPage + delta;
    if (newPage >= 1 && newPage <= totalPages) {
        currentPage = newPage;
        loadAlerts();
    }
}

async function closeAlert(alertId) {
    if (!confirm('Are you sure you want to close this alert?')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/alerts/${alertId}/close`, {
            method: 'POST'
        });
        
        if (response.ok) {
            loadAlerts();
            loadStats();
        } else {
            alert('Error closing alert');
        }
    } catch (error) {
        console.error('Error closing alert:', error);
        alert('Error closing alert');
    }
}

async function refreshData() {
    await Promise.all([loadStats(), loadAlerts()]);
}

async function runMonitoring() {
    if (!confirm('Run monitoring engine on all customers? This may take a few moments.')) {
        return;
    }
    
    alert('Monitoring engine started. Please wait...');
    // In a real implementation, this would trigger a background job
    setTimeout(() => {
        refreshData();
        alert('Monitoring complete!');
    }, 2000);
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    loadAlerts();
});


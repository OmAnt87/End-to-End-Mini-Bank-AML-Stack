let network = null;

// Load alert details
async function loadAlertDetails() {
    try {
        const response = await fetch(`/api/alerts/${alertId}`);
        const alert = await response.json();
        
        renderAlertInfo(alert);
    } catch (error) {
        console.error('Error loading alert details:', error);
        document.getElementById('alert-info').innerHTML = 
            '<div class="loading">Error loading alert details</div>';
    }
}

function renderAlertInfo(alert) {
    const riskClass = alert.risk_score >= 0.7 ? 'risk-high' : 
                     alert.risk_score >= 0.4 ? 'risk-medium' : 'risk-low';
    
    document.getElementById('alert-info').innerHTML = `
        <h2>Alert ${alert.alert_id}</h2>
        <div class="info-row">
            <div class="info-label">Customer:</div>
            <div class="info-value">${alert.customer_name || alert.customer_id} (${alert.customer_type})</div>
        </div>
        <div class="info-row">
            <div class="info-label">Alert Type:</div>
            <div class="info-value">${alert.alert_type}</div>
        </div>
        <div class="info-row">
            <div class="info-label">Reason:</div>
            <div class="info-value">${alert.reason}</div>
        </div>
        <div class="info-row">
            <div class="info-label">Risk Score:</div>
            <div class="info-value"><span class="risk-score ${riskClass}">${alert.risk_score.toFixed(2)}</span></div>
        </div>
        <div class="info-row">
            <div class="info-label">Status:</div>
            <div class="info-value">${alert.status}</div>
        </div>
        <div class="info-row">
            <div class="info-label">Created:</div>
            <div class="info-value">${new Date(alert.created_at).toLocaleString()}</div>
        </div>
        ${alert.status === 'OPEN' ? `
            <div style="margin-top: 15px;">
                <button onclick="closeAlert()" class="btn btn-danger">Close Alert</button>
            </div>
        ` : ''}
    `;
}

// Load transactions
async function loadTransactions() {
    try {
        const response = await fetch(`/api/alerts/${alertId}/transactions`);
        const transactions = await response.json();
        
        renderTransactions(transactions);
    } catch (error) {
        console.error('Error loading transactions:', error);
        document.getElementById('transactions-tbody').innerHTML = 
            '<tr><td colspan="6" class="loading">Error loading transactions</td></tr>';
    }
}

function renderTransactions(transactions) {
    const tbody = document.getElementById('transactions-tbody');
    
    if (transactions.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="loading">No transactions found</td></tr>';
        return;
    }
    
    tbody.innerHTML = transactions.map(txn => `
        <tr>
            <td>${new Date(txn.transaction_date).toLocaleDateString()}</td>
            <td>${txn.transaction_type}</td>
            <td>$${txn.amount.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}</td>
            <td>${txn.counterparty_name || 'N/A'}</td>
            <td>${txn.counterparty_country || 'N/A'}</td>
            <td>${txn.payment_method}</td>
        </tr>
    `).join('');
}

// Load graph
async function loadGraph() {
    try {
        const response = await fetch(`/api/alerts/${alertId}/graph`);
        const graphData = await response.json();
        
        renderGraph(graphData);
    } catch (error) {
        console.error('Error loading graph:', error);
        document.getElementById('graph-container').innerHTML = 
            '<div class="loading">Error loading graph</div>';
    }
}

function renderGraph(graphData) {
    const container = document.getElementById('graph-container');
    
    const nodes = new vis.DataSet(graphData.nodes);
    const edges = new vis.DataSet(graphData.edges);
    
    const data = {
        nodes: nodes,
        edges: edges
    };
    
    const options = {
        nodes: {
            shape: 'dot',
            size: 20,
            font: {
                size: 14
            },
            borderWidth: 2
        },
        edges: {
            width: 2,
            arrows: {
                to: {
                    enabled: true
                }
            },
            labelHighlightBold: false
        },
        physics: {
            stabilization: true
        },
        interaction: {
            hover: true,
            tooltipDelay: 100
        }
    };
    
    network = new vis.Network(container, data, options);
}

// Generate narrative
async function generateNarrative() {
    try {
        document.getElementById('narrative-content').textContent = 'Generating narrative...';
        const response = await fetch(`/api/alerts/${alertId}/narrative`);
        const data = await response.json();
        document.getElementById('narrative-content').textContent = data.narrative;
    } catch (error) {
        console.error('Error generating narrative:', error);
        document.getElementById('narrative-content').textContent = 'Error generating narrative';
    }
}

function downloadNarrative() {
    window.location.href = `/api/alerts/${alertId}/download-narrative`;
}

function showTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    document.getElementById(`tab-${tabName}`).classList.add('active');
    event.target.classList.add('active');
    
    // Load data for specific tabs
    if (tabName === 'graph' && !network) {
        loadGraph();
    } else if (tabName === 'narrative' && !document.getElementById('narrative-content').textContent) {
        generateNarrative();
    }
}

async function closeAlert() {
    if (!confirm('Are you sure you want to close this alert?')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/alerts/${alertId}/close`, {
            method: 'POST'
        });
        
        if (response.ok) {
            alert('Alert closed successfully');
            window.location.href = '/';
        } else {
            alert('Error closing alert');
        }
    } catch (error) {
        console.error('Error closing alert:', error);
        alert('Error closing alert');
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    loadAlertDetails();
    loadTransactions();
});


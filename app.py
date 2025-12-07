"""
Case Management UI
Flask web application for AML alert management
"""
from flask import Flask, render_template, jsonify, request, send_file
import sqlite3
import os
import sys
from datetime import datetime
import json

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from data.database import get_connection
from services.monitor.monitoring_engine import MonitoringEngine
from services.monitor.graph_analyzer import GraphAnalyzer
from services.narratives.narrative_generator import NarrativeGenerator

app = Flask(__name__)
app.config['SECRET_KEY'] = 'aml-stack-secret-key'

def get_customer_info(customer_id: str):
    """Get customer information"""
    conn = get_connection()
    cursor = conn.cursor()
    customer = cursor.execute('''
        SELECT customer_id, name, customer_type, country, registration_date, risk_score
        FROM customers
        WHERE customer_id = ?
    ''', (customer_id,)).fetchone()
    conn.close()
    return dict(customer) if customer else {}

@app.route('/')
def index():
    """Main dashboard - list of alerts"""
    return render_template('index.html')

@app.route('/api/alerts')
def get_alerts():
    """Get all alerts with pagination and filtering"""
    status = request.args.get('status', 'OPEN')
    alert_type = request.args.get('type', None)
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    
    conn = get_connection()
    cursor = conn.cursor()
    
    query = '''
        SELECT a.alert_id, a.customer_id, a.account_id, a.transaction_id,
               a.alert_type, a.reason, a.risk_score, a.status, a.created_at,
               c.name as customer_name, c.customer_type, c.country
        FROM alerts a
        LEFT JOIN customers c ON a.customer_id = c.customer_id
        WHERE 1=1
    '''
    params = []
    
    if status:
        query += ' AND a.status = ?'
        params.append(status)
    
    if alert_type:
        query += ' AND a.alert_type = ?'
        params.append(alert_type)
    
    query += ' ORDER BY a.risk_score DESC, a.created_at DESC'
    
    # Get total count
    count_query = query.replace('SELECT a.alert_id', 'SELECT COUNT(*) as total')
    total = cursor.execute(count_query, params).fetchone()['total']
    
    # Get paginated results
    query += ' LIMIT ? OFFSET ?'
    params.extend([per_page, (page - 1) * per_page])
    
    alerts = cursor.execute(query, params).fetchall()
    conn.close()
    
    return jsonify({
        'alerts': [dict(a) for a in alerts],
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_pages': (total + per_page - 1) // per_page
    })

@app.route('/api/alerts/<alert_id>')
def get_alert_detail(alert_id):
    """Get detailed alert information"""
    conn = get_connection()
    cursor = conn.cursor()
    
    alert = cursor.execute('''
        SELECT a.*, c.name as customer_name, c.customer_type, c.country, c.risk_score as customer_risk_score
        FROM alerts a
        LEFT JOIN customers c ON a.customer_id = c.customer_id
        WHERE a.alert_id = ?
    ''', (alert_id,)).fetchone()
    
    conn.close()
    
    if not alert:
        return jsonify({'error': 'Alert not found'}), 404
    
    return jsonify(dict(alert))

@app.route('/api/alerts/<alert_id>/transactions')
def get_alert_transactions(alert_id):
    """Get transaction history for alert's customer"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get customer_id from alert
    alert = cursor.execute('SELECT customer_id FROM alerts WHERE alert_id = ?', (alert_id,)).fetchone()
    if not alert:
        return jsonify({'error': 'Alert not found'}), 404
    
    customer_id = alert['customer_id']
    
    transactions = cursor.execute('''
        SELECT transaction_id, account_id, transaction_type, amount, currency,
               transaction_date, counterparty_account, counterparty_name,
               counterparty_country, payment_method, description
        FROM transactions
        WHERE customer_id = ?
        ORDER BY transaction_date DESC
        LIMIT 100
    ''', (customer_id,)).fetchall()
    
    conn.close()
    
    return jsonify([dict(t) for t in transactions])

@app.route('/api/alerts/<alert_id>/graph')
def get_alert_graph(alert_id):
    """Get transaction graph for alert's customer"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get customer_id from alert
    alert = cursor.execute('SELECT customer_id FROM alerts WHERE alert_id = ?', (alert_id,)).fetchone()
    if not alert:
        return jsonify({'error': 'Alert not found'}), 404
    
    customer_id = alert['customer_id']
    
    # Build graph
    graph_analyzer = GraphAnalyzer()
    graph = graph_analyzer.build_transaction_graph(customer_id)
    
    # Format for visualization
    nodes = []
    edges = []
    
    # Add customer node
    customer = get_customer_info(customer_id)
    nodes.append({
        'id': customer_id,
        'label': customer.get('name', customer_id),
        'type': 'customer',
        'group': 'customer'
    })
    
    # Add counterparty nodes and edges
    counterparty_map = {}
    for edge_data in graph['edges']:
        cp_id = edge_data['to']
        if cp_id not in counterparty_map:
            counterparty_map[cp_id] = {
                'id': cp_id,
                'label': cp_id[:20] + '...' if len(cp_id) > 20 else cp_id,
                'type': 'counterparty',
                'group': 'counterparty'
            }
            nodes.append(counterparty_map[cp_id])
        
        edges.append({
            'from': edge_data['from'],
            'to': edge_data['to'],
            'amount': edge_data['amount'],
            'label': f"${edge_data['amount']:,.2f}"
        })
    
    return jsonify({
        'nodes': nodes,
        'edges': edges
    })

@app.route('/api/alerts/<alert_id>/narrative')
def get_alert_narrative(alert_id):
    """Generate SAR narrative for alert"""
    generator = NarrativeGenerator()
    narrative = generator.generate_sar_narrative(alert_id)
    return jsonify({'narrative': narrative})

@app.route('/api/alerts/<alert_id>/download-narrative')
def download_narrative(alert_id):
    """Download SAR narrative as text file"""
    generator = NarrativeGenerator()
    narrative = generator.generate_sar_narrative(alert_id)
    
    # Create temporary file
    filename = f"sar_narrative_{alert_id}.txt"
    filepath = os.path.join('/tmp', filename)
    
    with open(filepath, 'w') as f:
        f.write(narrative)
    
    return send_file(filepath, as_attachment=True, download_name=filename)

@app.route('/api/customers/<customer_id>/risk-score')
def get_customer_risk_score(customer_id):
    """Get customer risk score"""
    engine = MonitoringEngine()
    risk_score = engine.get_customer_risk_score(customer_id)
    return jsonify({'customer_id': customer_id, 'risk_score': risk_score})

@app.route('/api/stats')
def get_stats():
    """Get dashboard statistics"""
    conn = get_connection()
    cursor = conn.cursor()
    
    stats = {}
    
    # Total alerts
    stats['total_alerts'] = cursor.execute('SELECT COUNT(*) as count FROM alerts').fetchone()['count']
    stats['open_alerts'] = cursor.execute("SELECT COUNT(*) as count FROM alerts WHERE status = 'OPEN'").fetchone()['count']
    stats['closed_alerts'] = cursor.execute("SELECT COUNT(*) as count FROM alerts WHERE status = 'CLOSED'").fetchone()['count']
    
    # Alerts by type
    stats['alerts_by_type'] = {}
    type_counts = cursor.execute('''
        SELECT alert_type, COUNT(*) as count
        FROM alerts
        GROUP BY alert_type
    ''').fetchall()
    for row in type_counts:
        stats['alerts_by_type'][row['alert_type']] = row['count']
    
    # Average risk score
    avg_risk = cursor.execute('SELECT AVG(risk_score) as avg FROM alerts WHERE status = "OPEN"').fetchone()
    stats['avg_risk_score'] = round(avg_risk['avg'], 2) if avg_risk['avg'] else 0.0
    
    # Total customers
    stats['total_customers'] = cursor.execute('SELECT COUNT(*) as count FROM customers').fetchone()['count']
    
    conn.close()
    
    return jsonify(stats)

@app.route('/alert/<alert_id>')
def alert_detail_page(alert_id):
    """Alert detail page"""
    return render_template('alert_detail.html', alert_id=alert_id)

@app.route('/api/alerts/<alert_id>/close', methods=['POST'])
def close_alert(alert_id):
    """Close an alert"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('UPDATE alerts SET status = ? WHERE alert_id = ?', ('CLOSED', alert_id))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Alert closed'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)


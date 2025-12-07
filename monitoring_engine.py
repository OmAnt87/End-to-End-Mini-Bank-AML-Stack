"""
Main Monitoring Engine
Orchestrates anomaly detection, rules engine, and graph analysis
"""
import uuid
from datetime import datetime
from typing import List, Dict
import sqlite3
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from data.database import get_connection
from services.monitor.anomaly_detector import AnomalyDetector
from services.monitor.rules_engine import RulesEngine
from services.monitor.graph_analyzer import GraphAnalyzer

class MonitoringEngine:
    def __init__(self):
        self.conn = get_connection()
        self.anomaly_detector = AnomalyDetector()
        self.rules_engine = RulesEngine()
        self.graph_analyzer = GraphAnalyzer()
    
    def scan_customer(self, customer_id: str) -> List[Dict]:
        """Run all monitoring checks on a customer"""
        all_alerts = []
        
        # Run anomaly detection
        anomaly_alerts = self.anomaly_detector.detect_all_anomalies(customer_id)
        for alert in anomaly_alerts:
            alert['alert_type'] = 'ANOMALY'
            all_alerts.append(alert)
        
        # Run rules engine
        rules_alerts = self.rules_engine.run_all_rules(customer_id)
        for alert in rules_alerts:
            alert['alert_type'] = 'RULE_VIOLATION'
            all_alerts.append(alert)
        
        # Run graph analysis
        graph_alerts = self.graph_analyzer.run_all_patterns(customer_id)
        for alert in graph_alerts:
            alert['alert_type'] = 'GRAPH_PATTERN'
            all_alerts.append(alert)
        
        return all_alerts
    
    def create_alert(self, customer_id: str, alert_data: Dict) -> str:
        """Create an alert record in the database"""
        alert_id = f"ALERT_{uuid.uuid4().hex[:12].upper()}"
        cursor = self.conn.cursor()
        
        cursor.execute('''
            INSERT INTO alerts 
            (alert_id, customer_id, account_id, transaction_id, alert_type, reason, risk_score, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            alert_id,
            customer_id,
            alert_data.get('account_id'),
            alert_data.get('transaction_id'),
            alert_data.get('alert_type', 'UNKNOWN'),
            alert_data.get('reason', ''),
            alert_data.get('risk_score', 0.5),
            'OPEN'
        ))
        
        self.conn.commit()
        return alert_id
    
    def scan_all_customers(self) -> int:
        """Scan all customers and create alerts"""
        cursor = self.conn.cursor()
        customers = cursor.execute('SELECT DISTINCT customer_id FROM customers').fetchall()
        
        total_alerts = 0
        for customer_row in customers:
            customer_id = customer_row['customer_id']
            alerts = self.scan_customer(customer_id)
            
            for alert_data in alerts:
                # Get account_id from transaction if available
                if alert_data.get('transaction_id'):
                    txn = cursor.execute(
                        'SELECT account_id FROM transactions WHERE transaction_id = ?',
                        (alert_data['transaction_id'],)
                    ).fetchone()
                    if txn:
                        alert_data['account_id'] = txn['account_id']
                
                self.create_alert(customer_id, alert_data)
                total_alerts += 1
        
        return total_alerts
    
    def get_customer_risk_score(self, customer_id: str) -> float:
        """Calculate overall risk score for a customer"""
        cursor = self.conn.cursor()
        
        # Get base risk score from customer record
        customer = cursor.execute(
            'SELECT risk_score FROM customers WHERE customer_id = ?', (customer_id,)
        ).fetchone()
        
        base_score = customer['risk_score'] if customer else 0.0
        
        # Get alert risk scores
        alerts = cursor.execute('''
            SELECT risk_score FROM alerts
            WHERE customer_id = ? AND status = 'OPEN'
        ''', (customer_id,)).fetchall()
        
        if not alerts:
            return base_score
        
        # Weighted average: base score (30%) + alert scores (70%)
        alert_scores = [a['risk_score'] for a in alerts]
        avg_alert_score = sum(alert_scores) / len(alert_scores)
        
        return round(base_score * 0.3 + avg_alert_score * 0.7, 2)

def main():
    """Main function to run monitoring"""
    print("Starting AML Monitoring Engine...")
    engine = MonitoringEngine()
    
    print("Scanning all customers...")
    total_alerts = engine.scan_all_customers()
    
    print(f"\nMonitoring complete! Created {total_alerts} alerts.")
    
    # Show summary
    cursor = engine.conn.cursor()
    summary = cursor.execute('''
        SELECT alert_type, COUNT(*) as count, AVG(risk_score) as avg_risk
        FROM alerts
        GROUP BY alert_type
    ''').fetchall()
    
    print("\nAlert Summary:")
    for row in summary:
        print(f"  {row['alert_type']}: {row['count']} alerts (avg risk: {row['avg_risk']:.2f})")

if __name__ == '__main__':
    main()


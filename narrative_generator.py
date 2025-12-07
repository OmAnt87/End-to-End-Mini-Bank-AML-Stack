"""
Narrative Generator Service
Generates SAR (Suspicious Activity Report) narratives from alerts and transaction data
"""
import sqlite3
from datetime import datetime
from typing import Dict, List
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from data.database import get_connection

class NarrativeGenerator:
    def __init__(self):
        self.conn = get_connection()
    
    def get_customer_info(self, customer_id: str) -> Dict:
        """Get customer information"""
        cursor = self.conn.cursor()
        customer = cursor.execute('''
            SELECT customer_id, name, customer_type, country, registration_date, risk_score
            FROM customers
            WHERE customer_id = ?
        ''', (customer_id,)).fetchone()
        
        return dict(customer) if customer else {}
    
    def get_alert_details(self, alert_id: str) -> Dict:
        """Get alert details"""
        cursor = self.conn.cursor()
        alert = cursor.execute('''
            SELECT alert_id, customer_id, account_id, transaction_id, alert_type, 
                   reason, risk_score, status, created_at
            FROM alerts
            WHERE alert_id = ?
        ''', (alert_id,)).fetchone()
        
        return dict(alert) if alert else {}
    
    def get_transaction_history(self, customer_id: str, limit: int = 50) -> List[Dict]:
        """Get transaction history for customer"""
        cursor = self.conn.cursor()
        transactions = cursor.execute('''
            SELECT transaction_id, account_id, transaction_type, amount, currency,
                   transaction_date, counterparty_account, counterparty_name,
                   counterparty_country, payment_method, description
            FROM transactions
            WHERE customer_id = ?
            ORDER BY transaction_date DESC
            LIMIT ?
        ''', (customer_id, limit)).fetchall()
        
        return [dict(t) for t in transactions]
    
    def get_all_alerts_for_customer(self, customer_id: str) -> List[Dict]:
        """Get all alerts for a customer"""
        cursor = self.conn.cursor()
        alerts = cursor.execute('''
            SELECT alert_id, alert_type, reason, risk_score, created_at, transaction_id
            FROM alerts
            WHERE customer_id = ? AND status = 'OPEN'
            ORDER BY risk_score DESC, created_at DESC
        ''', (customer_id,)).fetchall()
        
        return [dict(a) for a in alerts]
    
    def generate_sar_narrative(self, alert_id: str) -> str:
        """Generate SAR narrative from alert"""
        alert = self.get_alert_details(alert_id)
        if not alert:
            return "Alert not found."
        
        customer_id = alert['customer_id']
        customer = self.get_customer_info(customer_id)
        alerts = self.get_all_alerts_for_customer(customer_id)
        transactions = self.get_transaction_history(customer_id, limit=20)
        
        # Calculate summary statistics
        total_transactions = len(transactions)
        total_amount = sum(t['amount'] for t in transactions)
        high_value_txns = [t for t in transactions if t['amount'] >= 10000]
        cash_txns = [t for t in transactions if t['payment_method'] == 'CASH']
        
        # Build narrative
        narrative = []
        narrative.append("=" * 80)
        narrative.append("SUSPICIOUS ACTIVITY REPORT (SAR) NARRATIVE")
        narrative.append("=" * 80)
        narrative.append("")
        
        # Subject Information
        narrative.append("SUBJECT INFORMATION:")
        narrative.append(f"  Customer ID: {customer.get('customer_id', 'N/A')}")
        narrative.append(f"  Name: {customer.get('name', 'N/A')}")
        narrative.append(f"  Type: {customer.get('customer_type', 'N/A')}")
        narrative.append(f"  Country: {customer.get('country', 'N/A')}")
        narrative.append(f"  Registration Date: {customer.get('registration_date', 'N/A')}")
        narrative.append(f"  Risk Score: {customer.get('risk_score', 0.0):.2f}")
        narrative.append("")
        
        # Alert Summary
        narrative.append("ALERT SUMMARY:")
        narrative.append(f"  Alert ID: {alert['alert_id']}")
        narrative.append(f"  Alert Type: {alert['alert_type']}")
        narrative.append(f"  Reason: {alert['reason']}")
        narrative.append(f"  Risk Score: {alert['risk_score']:.2f}")
        narrative.append(f"  Date Created: {alert['created_at']}")
        narrative.append("")
        
        # All Alerts
        if len(alerts) > 1:
            narrative.append(f"ADDITIONAL ALERTS ({len(alerts) - 1}):")
            for a in alerts:
                if a['alert_id'] != alert_id:
                    narrative.append(f"  - {a['alert_type']}: {a['reason']} (Risk: {a['risk_score']:.2f})")
            narrative.append("")
        
        # Transaction Summary
        narrative.append("TRANSACTION SUMMARY:")
        narrative.append(f"  Total Transactions Reviewed: {total_transactions}")
        narrative.append(f"  Total Transaction Volume: ${total_amount:,.2f}")
        narrative.append(f"  High-Value Transactions (≥$10,000): {len(high_value_txns)}")
        narrative.append(f"  Cash Transactions: {len(cash_txns)}")
        narrative.append("")
        
        # Suspicious Activity Description
        narrative.append("DESCRIPTION OF SUSPICIOUS ACTIVITY:")
        narrative.append("")
        
        if alert['alert_type'] == 'ANOMALY':
            narrative.append(f"The subject's transaction activity exhibits anomalous patterns that deviate")
            narrative.append(f"significantly from their historical behavior. Specifically: {alert['reason']}")
        
        elif alert['alert_type'] == 'RULE_VIOLATION':
            narrative.append(f"The subject's transactions have triggered AML compliance rule violations.")
            narrative.append(f"Details: {alert['reason']}")
            if len(high_value_txns) > 0:
                narrative.append(f"")
                narrative.append(f"Notably, {len(high_value_txns)} transactions exceeded the $10,000 CTR threshold.")
        
        elif alert['alert_type'] == 'GRAPH_PATTERN':
            narrative.append(f"Network analysis reveals suspicious transaction patterns indicating potential")
            narrative.append(f"money laundering or structuring activity. Pattern detected: {alert['reason']}")
        
        narrative.append("")
        
        # Key Transactions
        if high_value_txns:
            narrative.append("KEY TRANSACTIONS OF CONCERN:")
            for i, txn in enumerate(high_value_txns[:10], 1):
                narrative.append(f"  {i}. Date: {txn['transaction_date']}")
                narrative.append(f"     Amount: ${txn['amount']:,.2f} ({txn['currency']})")
                narrative.append(f"     Type: {txn['transaction_type']} via {txn['payment_method']}")
                if txn['counterparty_name']:
                    narrative.append(f"     Counterparty: {txn['counterparty_name']} ({txn['counterparty_country']})")
                narrative.append("")
        
        # Conclusion
        narrative.append("CONCLUSION:")
        narrative.append(f"Based on the analysis of {total_transactions} transactions and {len(alerts)} alerts,")
        narrative.append(f"the subject's activity warrants filing this SAR. The cumulative risk score of")
        narrative.append(f"{alert['risk_score']:.2f} indicates a high probability of suspicious activity.")
        narrative.append("")
        narrative.append("RECOMMENDED ACTION:")
        narrative.append("  - File SAR with FinCEN")
        narrative.append("  - Continue monitoring subject's account activity")
        narrative.append("  - Consider enhanced due diligence review")
        narrative.append("")
        narrative.append("=" * 80)
        narrative.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        narrative.append("=" * 80)
        
        return "\n".join(narrative)
    
    def generate_brief_summary(self, alert_id: str) -> str:
        """Generate a brief summary for quick review"""
        alert = self.get_alert_details(alert_id)
        if not alert:
            return "Alert not found."
        
        customer = self.get_customer_info(alert['customer_id'])
        
        summary = f"Alert {alert['alert_id']}: {alert['alert_type']} - {alert['reason']}"
        summary += f" | Customer: {customer.get('name', 'N/A')} | Risk: {alert['risk_score']:.2f}"
        
        return summary


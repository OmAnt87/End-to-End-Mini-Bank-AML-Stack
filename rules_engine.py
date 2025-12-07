"""
Rules Engine Module
Implements AML compliance rules and thresholds
"""
import sqlite3
from typing import List, Dict
from datetime import datetime, timedelta
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from data.database import get_connection

class RulesEngine:
    def __init__(self):
        self.conn = get_connection()
    
    def check_ctr_threshold(self, customer_id: str, threshold: float = 10000) -> List[Dict]:
        """Check for Currency Transaction Report threshold violations"""
        cursor = self.conn.cursor()
        
        # Check single transactions over threshold
        transactions = cursor.execute('''
            SELECT transaction_id, amount, transaction_date, transaction_type
            FROM transactions
            WHERE customer_id = ? AND amount >= ?
            ORDER BY transaction_date DESC
        ''', (customer_id, threshold)).fetchall()
        
        alerts = []
        for txn in transactions:
            alerts.append({
                'transaction_id': txn['transaction_id'],
                'reason': f'CTR Threshold: Transaction of ${txn["amount"]:,.2f} exceeds ${threshold:,.2f}',
                'risk_score': 0.7
            })
        
        return alerts
    
    def check_daily_aggregate(self, customer_id: str, threshold: float = 10000) -> List[Dict]:
        """Check for daily aggregate transactions exceeding threshold"""
        cursor = self.conn.cursor()
        
        # Group transactions by date
        daily_totals = cursor.execute('''
            SELECT DATE(transaction_date) as date, SUM(amount) as total, COUNT(*) as count
            FROM transactions
            WHERE customer_id = ?
            GROUP BY DATE(transaction_date)
            HAVING total >= ?
            ORDER BY date DESC
        ''', (customer_id, threshold)).fetchall()
        
        alerts = []
        for day in daily_totals:
            # Get one transaction from that day for reference
            txn = cursor.execute('''
                SELECT transaction_id FROM transactions
                WHERE customer_id = ? AND DATE(transaction_date) = ?
                LIMIT 1
            ''', (customer_id, day['date'])).fetchone()
            
            if txn:
                alerts.append({
                    'transaction_id': txn['transaction_id'],
                    'reason': f'Daily Aggregate: ${day["total"]:,.2f} in {day["count"]} transactions on {day["date"]}',
                    'risk_score': 0.65
                })
        
        return alerts
    
    def check_rapid_account_activity(self, customer_id: str, threshold_count: int = 10) -> List[Dict]:
        """Check for rapid account activity (potential structuring)"""
        cursor = self.conn.cursor()
        
        # Check transactions in last 7 days
        cutoff = datetime.now() - timedelta(days=7)
        recent_txns = cursor.execute('''
            SELECT COUNT(*) as count, SUM(amount) as total
            FROM transactions
            WHERE customer_id = ? AND transaction_date >= ?
        ''', (customer_id, cutoff)).fetchone()
        
        alerts = []
        if recent_txns['count'] >= threshold_count:
            # Get latest transaction for reference
            latest = cursor.execute('''
                SELECT transaction_id FROM transactions
                WHERE customer_id = ? AND transaction_date >= ?
                ORDER BY transaction_date DESC
                LIMIT 1
            ''', (customer_id, cutoff)).fetchone()
            
            if latest:
                alerts.append({
                    'transaction_id': latest['transaction_id'],
                    'reason': f'Rapid Activity: {recent_txns["count"]} transactions totaling ${recent_txns["total"]:,.2f} in 7 days',
                    'risk_score': 0.6
                })
        
        return alerts
    
    def check_high_risk_countries(self, customer_id: str) -> List[Dict]:
        """Check for transactions to/from high-risk jurisdictions"""
        cursor = self.conn.cursor()
        
        high_risk_countries = ['Russia', 'Nigeria', 'UAE', 'North Korea']
        
        transactions = cursor.execute('''
            SELECT transaction_id, amount, counterparty_country, transaction_date
            FROM transactions
            WHERE customer_id = ? AND counterparty_country IN ({})
            ORDER BY transaction_date DESC
        '''.format(','.join(['?' for _ in high_risk_countries])),
        (customer_id,) + tuple(high_risk_countries)).fetchall()
        
        alerts = []
        for txn in transactions:
            alerts.append({
                'transaction_id': txn['transaction_id'],
                'reason': f'High-Risk Country: Transaction to {txn["counterparty_country"]} (${txn["amount"]:,.2f})',
                'risk_score': 0.8
            })
        
        return alerts
    
    def check_pep_transactions(self, customer_id: str) -> List[Dict]:
        """Check for transactions involving PEPs (Politically Exposed Persons)"""
        cursor = self.conn.cursor()
        
        # Simulate PEP name screening (in real system, this would query PEP database)
        pep_keywords = ['Minister', 'President', 'Ambassador', 'General', 'Senator']
        
        transactions = cursor.execute('''
            SELECT transaction_id, counterparty_name, amount, transaction_date
            FROM transactions
            WHERE customer_id = ?
        ''', (customer_id,)).fetchall()
        
        alerts = []
        for txn in transactions:
            counterparty = txn['counterparty_name'] or ''
            if any(keyword.lower() in counterparty.lower() for keyword in pep_keywords):
                alerts.append({
                    'transaction_id': txn['transaction_id'],
                    'reason': f'PEP Match: Transaction with potential PEP {counterparty} (${txn["amount"]:,.2f})',
                    'risk_score': 0.85
                })
        
        return alerts
    
    def run_all_rules(self, customer_id: str) -> List[Dict]:
        """Run all compliance rules"""
        all_alerts = []
        
        all_alerts.extend(self.check_ctr_threshold(customer_id))
        all_alerts.extend(self.check_daily_aggregate(customer_id))
        all_alerts.extend(self.check_rapid_account_activity(customer_id))
        all_alerts.extend(self.check_high_risk_countries(customer_id))
        all_alerts.extend(self.check_pep_transactions(customer_id))
        
        # Deduplicate
        seen = set()
        unique_alerts = []
        for alert in all_alerts:
            if alert['transaction_id'] not in seen:
                seen.add(alert['transaction_id'])
                unique_alerts.append(alert)
        
        return unique_alerts


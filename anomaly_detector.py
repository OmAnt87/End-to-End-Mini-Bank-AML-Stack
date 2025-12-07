"""
Anomaly Detection Module
Detects unusual transaction patterns using statistical methods
"""
import sqlite3
from typing import List, Dict
from datetime import datetime, timedelta
import statistics
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from data.database import get_connection

class AnomalyDetector:
    def __init__(self):
        self.conn = get_connection()
    
    def detect_amount_anomalies(self, customer_id: str, threshold_z_score: float = 2.5) -> List[Dict]:
        """Detect transactions with unusually high amounts"""
        cursor = self.conn.cursor()
        
        # Get all transactions for customer
        transactions = cursor.execute('''
            SELECT transaction_id, amount, transaction_date, transaction_type
            FROM transactions
            WHERE customer_id = ?
            ORDER BY transaction_date DESC
        ''', (customer_id,)).fetchall()
        
        if len(transactions) < 5:
            return []
        
        amounts = [t['amount'] for t in transactions]
        mean_amount = statistics.mean(amounts)
        stdev_amount = statistics.stdev(amounts) if len(amounts) > 1 else 0
        
        if stdev_amount == 0:
            return []
        
        anomalies = []
        for txn in transactions:
            z_score = abs((txn['amount'] - mean_amount) / stdev_amount)
            if z_score > threshold_z_score:
                anomalies.append({
                    'transaction_id': txn['transaction_id'],
                    'reason': f'Amount anomaly: ${txn["amount"]:,.2f} (Z-score: {z_score:.2f}, Mean: ${mean_amount:,.2f})',
                    'risk_score': min(0.9, 0.5 + (z_score - threshold_z_score) * 0.1)
                })
        
        return anomalies
    
    def detect_velocity_anomalies(self, customer_id: str, time_window_hours: int = 24) -> List[Dict]:
        """Detect rapid transaction patterns (structuring)"""
        cursor = self.conn.cursor()
        
        # Get recent transactions
        cutoff_time = datetime.now() - timedelta(hours=time_window_hours)
        transactions = cursor.execute('''
            SELECT transaction_id, amount, transaction_date, transaction_type
            FROM transactions
            WHERE customer_id = ? AND transaction_date >= ?
            ORDER BY transaction_date DESC
        ''', (customer_id, cutoff_time)).fetchall()
        
        if len(transactions) < 3:
            return []
        
        # Check for structuring pattern (multiple transactions just under threshold)
        total_amount = sum(t['amount'] for t in transactions)
        avg_amount = total_amount / len(transactions)
        
        # Suspicious if many transactions in short time
        if len(transactions) >= 5:
            return [{
                'transaction_id': transactions[0]['transaction_id'],
                'reason': f'Velocity anomaly: {len(transactions)} transactions totaling ${total_amount:,.2f} in {time_window_hours}h',
                'risk_score': min(0.85, 0.4 + len(transactions) * 0.05)
            }]
        
        return []
    
    def detect_cash_anomalies(self, customer_id: str, threshold: float = 10000) -> List[Dict]:
        """Detect large cash transactions"""
        cursor = self.conn.cursor()
        
        transactions = cursor.execute('''
            SELECT transaction_id, amount, transaction_date
            FROM transactions
            WHERE customer_id = ? AND payment_method = 'CASH' AND amount > ?
            ORDER BY transaction_date DESC
        ''', (customer_id, threshold)).fetchall()
        
        anomalies = []
        for txn in transactions:
            risk_score = min(0.95, 0.6 + (txn['amount'] / threshold - 1) * 0.1)
            anomalies.append({
                'transaction_id': txn['transaction_id'],
                'reason': f'Large cash transaction: ${txn["amount"]:,.2f} (threshold: ${threshold:,.2f})',
                'risk_score': risk_score
            })
        
        return anomalies
    
    def detect_international_anomalies(self, customer_id: str) -> List[Dict]:
        """Detect unusual international transaction patterns"""
        cursor = self.conn.cursor()
        
        # Get customer country
        customer = cursor.execute(
            'SELECT country FROM customers WHERE customer_id = ?', (customer_id,)
        ).fetchone()
        
        if not customer:
            return []
        
        customer_country = customer['country']
        
        # Find transactions to high-risk countries
        high_risk_countries = ['Russia', 'Nigeria', 'UAE']
        
        transactions = cursor.execute('''
            SELECT transaction_id, amount, counterparty_country, transaction_date
            FROM transactions
            WHERE customer_id = ? AND counterparty_country IN ({})
            ORDER BY transaction_date DESC
        '''.format(','.join(['?' for _ in high_risk_countries])), 
        (customer_id,) + tuple(high_risk_countries)).fetchall()
        
        anomalies = []
        for txn in transactions:
            anomalies.append({
                'transaction_id': txn['transaction_id'],
                'reason': f'Transaction to high-risk country: {txn["counterparty_country"]} (${txn["amount"]:,.2f})',
                'risk_score': 0.75
            })
        
        return anomalies
    
    def detect_all_anomalies(self, customer_id: str) -> List[Dict]:
        """Run all anomaly detection methods"""
        all_anomalies = []
        
        all_anomalies.extend(self.detect_amount_anomalies(customer_id))
        all_anomalies.extend(self.detect_velocity_anomalies(customer_id))
        all_anomalies.extend(self.detect_cash_anomalies(customer_id))
        all_anomalies.extend(self.detect_international_anomalies(customer_id))
        
        # Deduplicate by transaction_id
        seen = set()
        unique_anomalies = []
        for anomaly in all_anomalies:
            if anomaly['transaction_id'] not in seen:
                seen.add(anomaly['transaction_id'])
                unique_anomalies.append(anomaly)
        
        return unique_anomalies


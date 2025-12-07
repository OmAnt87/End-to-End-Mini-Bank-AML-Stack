"""
Graph Pattern Analyzer Module
Detects suspicious network patterns and relationships
"""
import sqlite3
from typing import List, Dict, Set, Tuple
from collections import defaultdict
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from data.database import get_connection

class GraphAnalyzer:
    def __init__(self):
        self.conn = get_connection()
    
    def build_transaction_graph(self, customer_id: str) -> Dict:
        """Build a graph of transaction relationships"""
        cursor = self.conn.cursor()
        
        # Get all transactions for customer
        transactions = cursor.execute('''
            SELECT transaction_id, counterparty_account, counterparty_name, 
                   counterparty_country, amount, transaction_date
            FROM transactions
            WHERE customer_id = ?
        ''', (customer_id,)).fetchall()
        
        # Build graph structure
        nodes = set()
        edges = []
        
        nodes.add(customer_id)
        
        for txn in transactions:
            counterparty = txn['counterparty_account'] or txn['counterparty_name']
            if counterparty:
                nodes.add(counterparty)
                edges.append({
                    'from': customer_id,
                    'to': counterparty,
                    'amount': txn['amount'],
                    'date': txn['transaction_date'],
                    'transaction_id': txn['transaction_id']
                })
        
        return {
            'nodes': list(nodes),
            'edges': edges,
            'customer_id': customer_id
        }
    
    def detect_common_counterparty(self, customer_id: str, threshold: int = 5) -> List[Dict]:
        """Detect transactions with same counterparty (potential layering)"""
        cursor = self.conn.cursor()
        
        # Count transactions per counterparty
        counterparty_counts = cursor.execute('''
            SELECT counterparty_account, counterparty_name, COUNT(*) as count, SUM(amount) as total
            FROM transactions
            WHERE customer_id = ? AND counterparty_account IS NOT NULL
            GROUP BY counterparty_account, counterparty_name
            HAVING count >= ?
            ORDER BY count DESC
        ''', (customer_id, threshold)).fetchall()
        
        alerts = []
        for cp in counterparty_counts:
            # Get latest transaction with this counterparty
            latest = cursor.execute('''
                SELECT transaction_id FROM transactions
                WHERE customer_id = ? AND counterparty_account = ?
                ORDER BY transaction_date DESC
                LIMIT 1
            ''', (customer_id, cp['counterparty_account'])).fetchone()
            
            if latest:
                alerts.append({
                    'transaction_id': latest['transaction_id'],
                    'reason': f'Common Counterparty: {cp["count"]} transactions totaling ${cp["total"]:,.2f} with {cp["counterparty_name"]}',
                    'risk_score': min(0.75, 0.5 + cp['count'] * 0.05)
                })
        
        return alerts
    
    def detect_round_tripping(self, customer_id: str) -> List[Dict]:
        """Detect round-tripping patterns (money going out and back)"""
        cursor = self.conn.cursor()
        
        # Get all counterparties
        counterparties = cursor.execute('''
            SELECT DISTINCT counterparty_account, counterparty_name
            FROM transactions
            WHERE customer_id = ? AND counterparty_account IS NOT NULL
        ''', (customer_id,)).fetchall()
        
        alerts = []
        for cp in counterparties:
            # Check if we have transactions both TO and FROM this counterparty
            # (In real system, would check reverse transactions)
            # For now, flag if multiple transactions with same counterparty
            txn_count = cursor.execute('''
                SELECT COUNT(*) as count FROM transactions
                WHERE customer_id = ? AND counterparty_account = ?
            ''', (customer_id, cp['counterparty_account'])).fetchone()
            
            if txn_count['count'] >= 3:
                latest = cursor.execute('''
                    SELECT transaction_id FROM transactions
                    WHERE customer_id = ? AND counterparty_account = ?
                    ORDER BY transaction_date DESC
                    LIMIT 1
                ''', (customer_id, cp['counterparty_account'])).fetchone()
                
                if latest:
                    alerts.append({
                        'transaction_id': latest['transaction_id'],
                        'reason': f'Round-Tripping Pattern: Multiple transactions with {cp["counterparty_name"]}',
                        'risk_score': 0.7
                    })
        
        return alerts
    
    def detect_funnel_accounts(self, customer_id: str, threshold: int = 3) -> List[Dict]:
        """Detect funnel account patterns (many small transactions to one account)"""
        cursor = self.conn.cursor()
        
        # Find accounts receiving many transactions
        funnel_accounts = cursor.execute('''
            SELECT counterparty_account, counterparty_name, COUNT(*) as count, SUM(amount) as total
            FROM transactions
            WHERE customer_id = ? AND counterparty_account IS NOT NULL
            GROUP BY counterparty_account, counterparty_name
            HAVING count >= ?
            ORDER BY count DESC
        ''', (customer_id, threshold)).fetchall()
        
        alerts = []
        for fa in funnel_accounts:
            avg_amount = fa['total'] / fa['count']
            # Flag if many small transactions funneling to one account
            if avg_amount < 5000 and fa['count'] >= threshold:
                latest = cursor.execute('''
                    SELECT transaction_id FROM transactions
                    WHERE customer_id = ? AND counterparty_account = ?
                    ORDER BY transaction_date DESC
                    LIMIT 1
                ''', (customer_id, fa['counterparty_account'])).fetchone()
                
                if latest:
                    alerts.append({
                        'transaction_id': latest['transaction_id'],
                        'reason': f'Funnel Account: {fa["count"]} transactions (avg ${avg_amount:,.2f}) to {fa["counterparty_name"]}',
                        'risk_score': 0.65
                    })
        
        return alerts
    
    def detect_network_clustering(self, customer_id: str) -> List[Dict]:
        """Detect if customer is part of a suspicious network cluster"""
        cursor = self.conn.cursor()
        
        # Get all counterparties
        counterparties = cursor.execute('''
            SELECT DISTINCT counterparty_account
            FROM transactions
            WHERE customer_id = ? AND counterparty_account IS NOT NULL
        ''', (customer_id,)).fetchall()
        
        # Check if any counterparty appears in other customers' transactions
        # (indicating shared network)
        shared_networks = []
        for cp in counterparties:
            other_customers = cursor.execute('''
                SELECT DISTINCT customer_id, COUNT(*) as count
                FROM transactions
                WHERE counterparty_account = ? AND customer_id != ?
                GROUP BY customer_id
            ''', (cp['counterparty_account'], customer_id)).fetchall()
            
            if len(other_customers) >= 2:
                shared_networks.append({
                    'counterparty': cp['counterparty_account'],
                    'shared_with': len(other_customers)
                })
        
        alerts = []
        if shared_networks:
            # Get a transaction for reference
            latest = cursor.execute('''
                SELECT transaction_id FROM transactions
                WHERE customer_id = ?
                ORDER BY transaction_date DESC
                LIMIT 1
            ''', (customer_id,)).fetchone()
            
            if latest:
                alerts.append({
                    'transaction_id': latest['transaction_id'],
                    'reason': f'Network Cluster: Customer shares {len(shared_networks)} counterparties with other customers',
                    'risk_score': 0.7
                })
        
        return alerts
    
    def run_all_patterns(self, customer_id: str) -> List[Dict]:
        """Run all graph pattern detection methods"""
        all_alerts = []
        
        all_alerts.extend(self.detect_common_counterparty(customer_id))
        all_alerts.extend(self.detect_round_tripping(customer_id))
        all_alerts.extend(self.detect_funnel_accounts(customer_id))
        all_alerts.extend(self.detect_network_clustering(customer_id))
        
        # Deduplicate
        seen = set()
        unique_alerts = []
        for alert in all_alerts:
            if alert['transaction_id'] not in seen:
                seen.add(alert['transaction_id'])
                unique_alerts.append(alert)
        
        return unique_alerts


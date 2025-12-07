"""
Data Generator Service
Simulates customer profiles, accounts, and transactions
"""
import random
import uuid
from datetime import datetime, timedelta
from typing import List, Dict
import sqlite3
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from data.database import get_connection, init_database

# Sample data pools
FIRST_NAMES = ['John', 'Jane', 'Michael', 'Sarah', 'David', 'Emily', 'Robert', 'Jessica', 
               'William', 'Ashley', 'James', 'Amanda', 'Christopher', 'Melissa', 'Daniel', 'Deborah']
LAST_NAMES = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis',
              'Rodriguez', 'Martinez', 'Hernandez', 'Lopez', 'Wilson', 'Anderson', 'Thomas', 'Taylor']
COUNTRIES = ['USA', 'UK', 'Canada', 'Germany', 'France', 'Japan', 'Australia', 'Switzerland',
             'Singapore', 'UAE', 'Brazil', 'Mexico', 'India', 'China', 'Russia', 'Nigeria']
CUSTOMER_TYPES = ['RETAIL', 'BUSINESS']
ACCOUNT_TYPES = ['CHECKING', 'SAVINGS', 'BUSINESS_CHECKING', 'BUSINESS_SAVINGS']
TRANSACTION_TYPES = ['DEPOSIT', 'WITHDRAWAL', 'TRANSFER', 'WIRE', 'CASH']
PAYMENT_METHODS = ['CASH', 'WIRE', 'ACH', 'CHECK', 'CARD']
BUSINESS_NAMES = ['Global Corp', 'Tech Solutions', 'Trade Partners', 'Import Export Ltd',
                  'International Trading', 'Merchant Services', 'Supply Chain Co', 'Logistics Inc']

class DataGenerator:
    def __init__(self):
        self.conn = get_connection()
        self.cursor = self.conn.cursor()
    
    def generate_customer(self, customer_type: str = None) -> str:
        """Generate a customer profile"""
        if customer_type is None:
            customer_type = random.choice(CUSTOMER_TYPES)
        
        customer_id = f"CUST_{uuid.uuid4().hex[:12].upper()}"
        name = self._generate_name(customer_type)
        country = random.choice(COUNTRIES)
        registration_date = datetime.now() - timedelta(days=random.randint(30, 3650))
        risk_score = round(random.uniform(0.0, 1.0), 2)
        
        self.cursor.execute('''
            INSERT INTO customers (customer_id, name, customer_type, country, registration_date, risk_score)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (customer_id, name, customer_type, country, registration_date.date(), risk_score))
        
        return customer_id
    
    def _generate_name(self, customer_type: str) -> str:
        """Generate customer name based on type"""
        if customer_type == 'BUSINESS':
            return random.choice(BUSINESS_NAMES)
        else:
            return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
    
    def generate_account(self, customer_id: str) -> str:
        """Generate an account for a customer"""
        account_id = f"ACC_{uuid.uuid4().hex[:12].upper()}"
        
        # Determine account type based on customer type
        customer = self.cursor.execute(
            'SELECT customer_type FROM customers WHERE customer_id = ?', (customer_id,)
        ).fetchone()
        
        if customer and customer['customer_type'] == 'BUSINESS':
            account_type = random.choice(['BUSINESS_CHECKING', 'BUSINESS_SAVINGS'])
        else:
            account_type = random.choice(['CHECKING', 'SAVINGS'])
        
        balance = round(random.uniform(1000, 1000000), 2)
        currency = random.choice(['USD', 'EUR', 'GBP', 'JPY', 'CHF'])
        opened_date = datetime.now() - timedelta(days=random.randint(0, 3650))
        
        self.cursor.execute('''
            INSERT INTO accounts (account_id, customer_id, account_type, balance, currency, opened_date)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (account_id, customer_id, account_type, balance, currency, opened_date.date()))
        
        return account_id
    
    def generate_transaction(self, account_id: str, customer_id: str, 
                           transaction_type: str = None, amount: float = None) -> str:
        """Generate a transaction"""
        transaction_id = f"TXN_{uuid.uuid4().hex[:12].upper()}"
        
        if transaction_type is None:
            transaction_type = random.choice(TRANSACTION_TYPES)
        
        if amount is None:
            # Generate realistic amounts based on type
            if transaction_type == 'CASH':
                amount = round(random.uniform(100, 10000), 2)
            elif transaction_type == 'WIRE':
                amount = round(random.uniform(1000, 500000), 2)
            else:
                amount = round(random.uniform(50, 50000), 2)
        
        payment_method = random.choice(PAYMENT_METHODS)
        if transaction_type == 'CASH':
            payment_method = 'CASH'
        elif transaction_type == 'WIRE':
            payment_method = 'WIRE'
        
        # Generate counterparty info
        counterparty_account = f"ACC_{uuid.uuid4().hex[:12].upper()}"
        counterparty_name = random.choice(FIRST_NAMES) + " " + random.choice(LAST_NAMES)
        counterparty_country = random.choice(COUNTRIES)
        
        # Generate transaction date (within last 90 days)
        transaction_date = datetime.now() - timedelta(days=random.randint(0, 90))
        
        description = f"{transaction_type} transaction via {payment_method}"
        
        self.cursor.execute('''
            INSERT INTO transactions 
            (transaction_id, account_id, customer_id, transaction_type, amount, currency,
             transaction_date, counterparty_account, counterparty_name, counterparty_country,
             payment_method, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (transaction_id, account_id, customer_id, transaction_type, amount, 'USD',
              transaction_date, counterparty_account, counterparty_name, counterparty_country,
              payment_method, description))
        
        return transaction_id
    
    def generate_suspicious_transaction(self, account_id: str, customer_id: str) -> str:
        """Generate a suspicious transaction (high amount, unusual pattern)"""
        # High-value cash transaction
        amount = round(random.uniform(50000, 200000), 2)
        return self.generate_transaction(account_id, customer_id, 'CASH', amount)
    
    def generate_batch(self, num_customers: int = 50, transactions_per_customer: int = 20,
                      suspicious_ratio: float = 0.1):
        """Generate a batch of customers, accounts, and transactions"""
        print(f"Generating {num_customers} customers...")
        
        customers = []
        for i in range(num_customers):
            customer_id = self.generate_customer()
            customers.append(customer_id)
            
            # Generate 1-3 accounts per customer
            num_accounts = random.randint(1, 3)
            for _ in range(num_accounts):
                account_id = self.generate_account(customer_id)
                
                # Generate transactions
                num_transactions = random.randint(5, transactions_per_customer)
                suspicious_count = int(num_transactions * suspicious_ratio)
                
                for j in range(num_transactions):
                    if j < suspicious_count:
                        self.generate_suspicious_transaction(account_id, customer_id)
                    else:
                        self.generate_transaction(account_id, customer_id)
            
            if (i + 1) % 10 == 0:
                print(f"  Generated {i + 1}/{num_customers} customers")
                self.conn.commit()
        
        self.conn.commit()
        print(f"Generated {num_customers} customers with accounts and transactions")
        return customers
    
    def close(self):
        """Close database connection"""
        self.conn.close()

def main():
    """Main function to generate sample data"""
    print("Initializing database...")
    init_database()
    
    print("\nStarting data generation...")
    generator = DataGenerator()
    
    try:
        # Generate batch of data
        generator.generate_batch(
            num_customers=100,
            transactions_per_customer=30,
            suspicious_ratio=0.15
        )
        print("\nData generation completed successfully!")
    except Exception as e:
        print(f"Error during data generation: {e}")
        raise
    finally:
        generator.close()

if __name__ == '__main__':
    main()


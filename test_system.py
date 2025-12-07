#!/usr/bin/env python3
"""
Test script to verify the AML Stack system works correctly
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    try:
        from data.database import get_connection, init_database
        from services.generator.data_generator import DataGenerator
        from services.monitor.monitoring_engine import MonitoringEngine
        from services.narratives.narrative_generator import NarrativeGenerator
        from ui.app import app
        print("  [OK] All imports successful")
        return True
    except Exception as e:
        print(f"  [ERROR] Import error: {e}")
        return False

def test_database():
    """Test database connection and schema"""
    print("Testing database...")
    try:
        from data.database import get_connection
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check tables exist
        tables = cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name IN ('customers', 'accounts', 'transactions', 'alerts')
        """).fetchall()
        
        if len(tables) == 4:
            print("  [OK] All tables exist")
        else:
            print(f"  [ERROR] Missing tables. Found: {[t[0] for t in tables]}")
            return False
        
        # Check for data
        customers = cursor.execute("SELECT COUNT(*) as count FROM customers").fetchone()
        alerts = cursor.execute("SELECT COUNT(*) as count FROM alerts").fetchone()
        
        print(f"  [OK] Database has {customers['count']} customers and {alerts['count']} alerts")
        conn.close()
        return True
    except Exception as e:
        print(f"  [ERROR] Database error: {e}")
        return False

def test_flask_app():
    """Test Flask app routes"""
    print("Testing Flask app...")
    try:
        from ui.app import app
        with app.test_client() as client:
            # Test main page
            response = client.get('/')
            if response.status_code == 200:
                print("  [OK] Main page loads")
            else:
                print(f"  [ERROR] Main page returned {response.status_code}")
                return False
            
            # Test API endpoints
            response = client.get('/api/stats')
            if response.status_code == 200:
                print("  [OK] Stats API works")
            else:
                print(f"  [ERROR] Stats API returned {response.status_code}")
                return False
            
            response = client.get('/api/alerts')
            if response.status_code == 200:
                data = response.get_json()
                print(f"  [OK] Alerts API works ({data.get('total', 0)} alerts)")
            else:
                print(f"  [ERROR] Alerts API returned {response.status_code}")
                return False
        
        return True
    except Exception as e:
        print(f"  [ERROR] Flask app error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("=" * 60)
    print("AML Stack System Test")
    print("=" * 60)
    print()
    
    results = []
    results.append(("Imports", test_imports()))
    results.append(("Database", test_database()))
    results.append(("Flask App", test_flask_app()))
    
    print()
    print("=" * 60)
    print("Test Results:")
    print("=" * 60)
    
    all_passed = True
    for name, passed in results:
        status = "PASS" if passed else "FAIL"
        print(f"  {name}: {status}")
        if not passed:
            all_passed = False
    
    print()
    if all_passed:
        print("[SUCCESS] All tests passed! System is ready to use.")
        print()
        print("To start the web UI, run:")
        print("  cd ui")
        print("  python app.py")
        print()
        print("Then open http://localhost:5000 in your browser")
    else:
        print("[FAILURE] Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == '__main__':
    main()


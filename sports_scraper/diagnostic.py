"""
Diagnostic script to check the sports scraper setup
"""
import sys

def check_imports():
    """Check if all required modules are importable"""
    print("=" * 60)
    print("CHECKING IMPORTS")
    print("=" * 60)
    
    modules = ['schedule', 'requests', 'mysql.connector']
    for module in modules:
        try:
            __import__(module)
            print(f"✓ {module:<30} OK")
        except ImportError as e:
            print(f"✗ {module:<30} FAILED: {e}")
            return False
    return True

def check_database_connection():
    """Test MySQL connection"""
    print("\n" + "=" * 60)
    print("CHECKING DATABASE CONNECTION")
    print("=" * 60)
    
    try:
        import mysql.connector
        from scraper.database import get_connection
        
        conn = get_connection()
        cursor = conn.cursor()
        
        print("✓ MySQL connection established")
        
        # Check if database exists
        cursor.execute("SELECT DATABASE()")
        db = cursor.fetchone()
        print(f"✓ Connected to database: {db[0]}")
        
        # Check tables
        cursor.execute("""
            SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_SCHEMA = 'sports_data'
        """)
        tables = cursor.fetchall()
        
        if tables:
            print(f"✓ Found {len(tables)} tables:")
            for table in tables:
                print(f"  - {table[0]}")
        else:
            print("✗ No tables found in database")
            print("  Run database.sql to create tables")
            
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        print("\n  Troubleshooting:")
        print("  1. Check if MySQL is running")
        print("  2. Verify credentials in database.py")
        print("  3. Create database: mysql -u root -p < database.sql")
        return False

def check_api_connectivity():
    """Test ESPN API connectivity"""
    print("\n" + "=" * 60)
    print("CHECKING ESPN API CONNECTIVITY")
    print("=" * 60)
    
    try:
        import requests
        from scraper.espn_api import get_scoreboard
        
        print("Testing ESPN API...")
        data = get_scoreboard()
        
        if 'events' in data:
            print(f"✓ ESPN API working")
            print(f"✓ Found {len(data['events'])} events")
            return True
        else:
            print("✗ Unexpected API response format")
            return False
            
    except Exception as e:
        print(f"✗ API connectivity failed: {e}")
        print("  Check internet connection and ESPN API availability")
        return False

def main():
    print("\n" + "=" * 60)
    print("SPORTS SCRAPER DIAGNOSTIC TOOL")
    print("=" * 60)
    
    results = {
        'imports': check_imports(),
        'database': check_database_connection(),
        'api': check_api_connectivity()
    }
    
    print("\n" + "=" * 60)
    print("DIAGNOSTIC SUMMARY")
    print("=" * 60)
    
    for check, status in results.items():
        status_str = "✓ PASS" if status else "✗ FAIL"
        print(f"{check.upper():<30} {status_str}")
    
    all_pass = all(results.values())
    
    if all_pass:
        print("\n✓ All checks passed! Scraper is ready to run.")
        return 0
    else:
        print("\n✗ Some checks failed. See details above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

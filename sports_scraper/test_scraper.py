"""
Test script to run scraper and check data insertion
"""
import sys
from scraper.fixtures_scraper import scrape_matches
from scraper.standings_scraper import scrape_standings
from scraper.news_scraper import scrape_news
from scraper.database import get_connection

def check_data_counts():
    """Check how many records are in each table"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        tables = {
            'matches': 'SELECT COUNT(*) FROM matches',
            'standings': 'SELECT COUNT(*) FROM standings',
            'news': 'SELECT COUNT(*) FROM news'
        }
        
        print("\nDATA IN TABLES BEFORE SCRAPING:")
        print("-" * 50)
        for table, query in tables.items():
            cursor.execute(query)
            count = cursor.fetchone()[0]
            print(f"{table:<20} {count} records")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"Error checking data: {e}")

def run_tests():
    """Run scraper functions and check results"""
    print("=" * 60)
    print("RUNNING SPORTS SCRAPER TEST")
    print("=" * 60)
    
    check_data_counts()
    
    print("\n" + "=" * 60)
    print("SCRAPING DATA...")
    print("=" * 60)
    
    try:
        print("\n1. Scraping matches...")
        scrape_matches()
    except Exception as e:
        print(f"✗ Matches scraping failed: {e}")
    
    try:
        print("\n2. Scraping standings...")
        scrape_standings()
    except Exception as e:
        print(f"✗ Standings scraping failed: {e}")
    
    try:
        print("\n3. Scraping news...")
        scrape_news()
    except Exception as e:
        print(f"✗ News scraping failed: {e}")
    
    print("\n" + "=" * 60)
    print("DATA IN TABLES AFTER SCRAPING:")
    print("-" * 50)
    check_data_counts()
    
    print("\n" + "=" * 60)
    print("✓ Scraping test completed!")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()

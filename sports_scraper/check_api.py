"""
Check actual API response structures
"""
from scraper.espn_api import get_scoreboard, get_standings, get_news
import json

print("=" * 80)
print("CHECKING SCOREBOARD RESPONSE STRUCTURE")
print("=" * 80)
try:
    data = get_scoreboard()
    print(json.dumps(data, indent=2)[:1000])
    print("\n... (truncated)")
except Exception as e:
    print(f"Error: {e}")

print("\n" + "=" * 80)
print("CHECKING STANDINGS RESPONSE STRUCTURE")
print("=" * 80)
try:
    data = get_standings()
    print(json.dumps(data, indent=2)[:1000])
    print("\n... (truncated)")
except Exception as e:
    print(f"Error: {e}")

print("\n" + "=" * 80)
print("CHECKING NEWS RESPONSE STRUCTURE")
print("=" * 80)
try:
    data = get_news()
    print(json.dumps(data, indent=2)[:1000])
    print("\n... (truncated)")
except Exception as e:
    print(f"Error: {e}")

"""
Detailed API response analysis
"""
from scraper.espn_api import get_scoreboard, get_standings, get_news
import json

print("=" * 80)
print("DETAILED SCOREBOARD STRUCTURE")
print("=" * 80)
data = get_scoreboard()
print(f"Events: {len(data.get('events', []))}")
if data.get('events'):
    print(f"First event keys: {data['events'][0].keys()}")
    print(f"Event structure: {json.dumps(data['events'][0], indent=2)[:500]}")

print("\n" + "=" * 80)
print("DETAILED STANDINGS DATA")
print("=" * 80)
data = get_standings()
print(f"Standings structure: {json.dumps(data, indent=2)[:1000]}")

print("\n" + "=" * 80)
print("DETAILED NEWS DATA")
print("=" * 80)
data = get_news()
print(f"News structure: {json.dumps(data, indent=2)[:1000]}")

print("\n" + "=" * 80)
print("TRYING ALTERNATIVE NEWS SOURCE")
print("=" * 80)
import requests
try:
    url = "https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/news"
    response = requests.get(url)
    data = response.json()
    print(f"Response status: {response.status_code}")
    print(f"Response: {json.dumps(data, indent=2)[:800]}")
except Exception as e:
    print(f"Error: {e}")

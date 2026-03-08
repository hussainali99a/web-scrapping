"""
Check standings endpoint responses
"""
import requests
import json

print("=" * 80)
print("CHECKING STANDINGS ENDPOINTS")
print("=" * 80)

urls = [
    "https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/standings",
    "https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/teams",
    "https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/competitions",
]

for url in urls:
    print(f"\n\nURL: {url}")
    print("-" * 80)
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        print(f"Status: {response.status_code}")
        print(f"Data type: {type(data)}")
        if isinstance(data, dict):
            print(f"Keys: {list(data.keys())[:10]}")
        if response.status_code == 200:
            print(f"Response: {json.dumps(data, indent=2)[:1500]}")
    except Exception as e:
        print(f"Error: {e}")

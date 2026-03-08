import requests

BASE_URL = "https://site.api.espn.com/apis/site/v2/sports"

def get_scoreboard(league="eng.1"):
    url = f"{BASE_URL}/soccer/{league}/scoreboard"
    response = requests.get(url)
    data = response.json()
    return data

def get_standings(league="eng.1"):
    """Get standings data - try multiple endpoints"""
    # First try: standings endpoint
    url = f"{BASE_URL}/soccer/{league}/standings"
    response = requests.get(url)
    data = response.json()
    
    if data and 'standings' in data:
        return data
    
    # Alternative: try teams list which might have standings
    url = f"{BASE_URL}/soccer/{league}/teams"
    response = requests.get(url)
    data = response.json()
    
    return {'standings': data.get('teams', [])}

def get_news(league="eng.1"):
    """Get news from league-specific endpoint"""
    url = f"{BASE_URL}/soccer/{league}/news"
    response = requests.get(url)
    data = response.json()
    
    # Return the articles
    return {'articles': data.get('articles', [])}
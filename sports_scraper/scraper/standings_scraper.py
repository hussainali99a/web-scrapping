from scraper.espn_api import get_standings
from scraper.database import get_connection

def scrape_standings():
    try:
        data = get_standings()

        conn = get_connection()
        cursor = conn.cursor()

        # Check if standings data exists
        standings_data = data.get('standings', [])
        
        if not standings_data:
            print("No standings data available")
            conn.close()
            return

        teams_found = 0
        
        for item in standings_data:
            try:
                # Handle different response formats
                if isinstance(item, dict):
                    # If it's a team object with stats
                    if 'displayName' in item and ('stats' in item or 'record' in item):
                        name = item.get("displayName", "")
                        
                        # Try to extract stats
                        stats = item.get("stats", [])
                        record = item.get("record", {})
                        
                        if stats:
                            position = stats[0]["value"] if len(stats) > 0 else 0
                            played = stats[3]["value"] if len(stats) > 3 else 0
                            wins = stats[6]["value"] if len(stats) > 6 else 0
                            draws = stats[7]["value"] if len(stats) > 7 else 0
                            losses = stats[1]["value"] if len(stats) > 1 else 0
                            points = stats[8]["value"] if len(stats) > 8 else 0
                        else:
                            # Try record format
                            position = item.get("rank", 0)
                            played = record.get("summary", {}).get("displayValue", "0-0-0").count('-') + 1 if 'summary' in record else 0
                            wins = record.get("wins", 0) if isinstance(record.get("wins"), int) else 0
                            draws = record.get("draws", 0) if isinstance(record.get("draws"), int) else 0
                            losses = record.get("losses", 0) if isinstance(record.get("losses"), int) else 0
                            points = item.get("points", 0)

                        sql = """
                        INSERT INTO standings
                        (team, position, played, wins, draws, losses, points)
                        VALUES (%s,%s,%s,%s,%s,%s,%s)
                        ON DUPLICATE KEY UPDATE
                        position = VALUES(position),
                        played = VALUES(played),
                        wins = VALUES(wins),
                        draws = VALUES(draws),
                        losses = VALUES(losses),
                        points = VALUES(points)
                        """

                        cursor.execute(sql, (name, position, played, wins, draws, losses, points))
                        teams_found += 1
                        
                    # Handle nested standings format
                    elif 'entries' in item:
                        for team in item['entries']:
                            name = team.get("team", {}).get("displayName", "")
                            stats = team.get("stats", [])

                            position = stats[0]["value"] if len(stats) > 0 else 0
                            played = stats[3]["value"] if len(stats) > 3 else 0
                            wins = stats[6]["value"] if len(stats) > 6 else 0
                            draws = stats[7]["value"] if len(stats) > 7 else 0
                            losses = stats[1]["value"] if len(stats) > 1 else 0
                            points = stats[8]["value"] if len(stats) > 8 else 0

                            sql = """
                            INSERT INTO standings
                            (team, position, played, wins, draws, losses, points)
                            VALUES (%s,%s,%s,%s,%s,%s,%s)
                            ON DUPLICATE KEY UPDATE
                            position = VALUES(position),
                            played = VALUES(played),
                            wins = VALUES(wins),
                            draws = VALUES(draws),
                            losses = VALUES(losses),
                            points = VALUES(points)
                            """

                            cursor.execute(sql, (name, position, played, wins, draws, losses, points))
                            teams_found += 1
            except Exception as e:
                print(f"Error processing standings entry: {e}")
                continue

        conn.commit()
        cursor.close()
        conn.close()

        print(f"Standings Updated - {teams_found} teams")
    
    except Exception as e:
        print(f"Standings scraping error: {e}")
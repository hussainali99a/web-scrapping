from scraper.espn_api import get_scoreboard
from scraper.database import get_connection
from datetime import datetime

def scrape_matches():

    data = get_scoreboard()

    conn = get_connection()
    cursor = conn.cursor()

    if "events" not in data:
        print("No events data found")
        conn.close()
        return

    for event in data["events"]:
        try:
            match_id = event["id"]
            name = event["name"]
            date_str = event["date"]  # ISO format: '2026-03-05T20:00Z'
            status = event["status"]["type"]["description"]

            # Convert ISO datetime to MySQL format
            try:
                dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                match_date = dt.strftime('%Y-%m-%d %H:%M:%S')
            except:
                match_date = date_str

            teams = event["competitions"][0]["competitors"]

            home_team = teams[0]["team"]["displayName"]
            away_team = teams[1]["team"]["displayName"]

            home_score = teams[0]["score"]
            away_score = teams[1]["score"]

            sql = """
            INSERT INTO matches
            (match_id, league, home_team, away_team, home_score, away_score, match_date, status)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            ON DUPLICATE KEY UPDATE
            home_score = VALUES(home_score),
            away_score = VALUES(away_score),
            status = VALUES(status)
            """

            cursor.execute(sql, (
                match_id,
                "Premier League",
                home_team,
                away_team,
                home_score,
                away_score,
                match_date,
                status
            ))
        except Exception as e:
            print(f"Error processing event: {e}")
            continue

    conn.commit()
    cursor.close()
    conn.close()

    print("Matches Updated")
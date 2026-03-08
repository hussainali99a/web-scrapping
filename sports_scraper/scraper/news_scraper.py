from scraper.espn_api import get_news
from scraper.database import get_connection
from datetime import datetime

def scrape_news():
    try:
        data = get_news()

        conn = get_connection()
        cursor = conn.cursor()

        articles = data.get('articles', [])
        
        if not articles:
            print("No news articles found")
            conn.close()
            return

        articles_added = 0
        
        for article in articles:
            try:
                title = article.get("headline", "")
                description = article.get("description", "")
                published_str = article.get("published", "")
                
                # Get the web link safely
                link = ""
                if "links" in article and "web" in article["links"]:
                    link = article["links"]["web"].get("href", "")
                elif "links" in article and len(article["links"]) > 0:
                    link = article["links"][0].get("href", "")

                # Convert ISO datetime to MySQL format
                try:
                    dt = datetime.fromisoformat(published_str.replace('Z', '+00:00'))
                    published = dt.strftime('%Y-%m-%d %H:%M:%S')
                except:
                    published = published_str

                sql = """
                INSERT INTO news (title, description, published, link)
                VALUES (%s,%s,%s,%s)
                ON DUPLICATE KEY UPDATE
                description = VALUES(description),
                published = VALUES(published)
                """

                cursor.execute(sql, (title, description, published, link))
                articles_added += 1
            except Exception as e:
                print(f"Error processing article: {e}")
                continue

        conn.commit()
        cursor.close()
        conn.close()

        print(f"News Updated - {articles_added} articles")
    
    except Exception as e:
        print(f"News scraping error: {e}")
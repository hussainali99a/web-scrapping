import schedule
import time

from scraper.fixtures_scraper import scrape_matches
from scraper.standings_scraper import scrape_standings
from scraper.news_scraper import scrape_news

def job():

    scrape_matches()
    scrape_standings()
    scrape_news()

schedule.every(15).minutes.do(job)

while True:
    schedule.run_pending()
    time.sleep(1)
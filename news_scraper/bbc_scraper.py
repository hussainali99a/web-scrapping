import requests
from bs4 import BeautifulSoup
import schedule
import time
from datetime import datetime

# --------------------------------
# Scraper Function
# --------------------------------

def scrape_bbc_headlines():

    print("Scraping BBC headlines...")

    url = "https://www.bbc.com/news"

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(url, headers=headers)

    soup = BeautifulSoup(response.text, "html.parser")

    headlines = soup.select("h2")

    today = datetime.now().strftime("%Y-%m-%d")

    filename = f"bbc_headlines_{today}.txt"

    with open(filename, "a", encoding="utf-8") as file:

        file.write("\n\n===== Scraped at {} =====\n".format(datetime.now()))

        for headline in headlines:

            title = headline.get_text(strip=True)

            parent = headline.find_parent("a")

            if parent and parent.get("href"):

                link = parent["href"]

                if not link.startswith("http"):
                    link = "https://www.bbc.com" + link

                file.write(f"{title}\n")
                file.write(f"{link}\n\n")

    print("Headlines saved to TXT file")


# --------------------------------
# Run scraper every 10 minutes
# --------------------------------

schedule.every(10).minutes.do(scrape_bbc_headlines)

print("BBC headline scraper started...")

scrape_bbc_headlines()

while True:
    schedule.run_pending()
    time.sleep(1)
import requests
from bs4 import BeautifulSoup
import schedule
import time
from datetime import datetime

output_file = "news_data.txt"

headers = {
    "User-Agent": "Mozilla/5.0"
}

# ----------------------------------
# SAVE DATA FUNCTION
# ----------------------------------

def save_news(source, headline, link):

    with open(output_file, "a", encoding="utf-8") as f:

        line = f"{datetime.now()} | {source} | {headline} | {link}\n"

        f.write(line)


# ----------------------------------
# BBC SCRAPER
# ----------------------------------

def scrape_bbc():

    url = "https://www.bbc.com/news"

    response = requests.get(url, headers=headers)

    soup = BeautifulSoup(response.text, "html.parser")

    headlines = soup.select("h2")

    for h in headlines:

        title = h.get_text(strip=True)

        parent = h.find_parent("a")

        if parent and parent.get("href"):

            link = parent["href"]

            if not link.startswith("http"):
                link = "https://www.bbc.com" + link

            save_news("BBC", title, link)


# ----------------------------------
# CNN SCRAPER
# ----------------------------------

def scrape_cnn():

    url = "https://edition.cnn.com"

    response = requests.get(url, headers=headers)

    soup = BeautifulSoup(response.text, "html.parser")

    headlines = soup.select("h3")

    for h in headlines:

        title = h.get_text(strip=True)

        parent = h.find_parent("a")

        if parent and parent.get("href"):

            link = parent["href"]

            if not link.startswith("http"):
                link = "https://edition.cnn.com" + link

            save_news("CNN", title, link)


# ----------------------------------
# REUTERS SCRAPER
# ----------------------------------

def scrape_reuters():

    url = "https://www.reuters.com/world/"

    response = requests.get(url, headers=headers)

    soup = BeautifulSoup(response.text, "html.parser")

    headlines = soup.select("h3")

    for h in headlines:

        title = h.get_text(strip=True)

        parent = h.find_parent("a")

        if parent and parent.get("href"):

            link = "https://www.reuters.com" + parent["href"]

            save_news("Reuters", title, link)


# ----------------------------------
# GUARDIAN SCRAPER
# ----------------------------------

def scrape_guardian():

    url = "https://www.theguardian.com/international"

    response = requests.get(url, headers=headers)

    soup = BeautifulSoup(response.text, "html.parser")

    headlines = soup.select("a[data-link-name='article']")

    for h in headlines:

        title = h.get_text(strip=True)

        link = h.get("href")

        if title and link:

            save_news("Guardian", title, link)


# ----------------------------------
# MAIN PIPELINE
# ----------------------------------

def run_pipeline():

    print("Running news pipeline...")

    scrape_bbc()
    scrape_cnn()
    scrape_reuters()
    scrape_guardian()

    print("Scraping completed")


# ----------------------------------
# RUN EVERY 10 MIN
# ----------------------------------

schedule.every(10).minutes.do(run_pipeline)

print("News monitoring started...")

run_pipeline()

while True:

    schedule.run_pending()

    time.sleep(1)
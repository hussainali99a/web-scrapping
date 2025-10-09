import requests
from bs4 import BeautifulSoup
import re
import os

# --- CONFIGURATION ---
URL = "https://www.freecodecamp.org/news/command-line-for-beginners/"
# ---------------------

def scrape_article(url):
    """
    Fetches an article from a URL, extracts the title and body content,
    and returns them.
    """
    print(f"Fetching article from: {url}")
    
    try:
        # 1. Fetch the HTML content
        response = requests.get(url, timeout=10)
        response.raise_for_status() # Raise an HTTPError for bad responses (4xx or 5xx)
    except requests.exceptions.RequestException as e:
        print(f"Error fetching URL: {e}")
        return None, None

    # 2. Parse the HTML
    soup = BeautifulSoup(response.content, 'html.parser')

    # 3. Extract the Title (using the h1 tag in the main article header)
    try:
        # The main title is usually the <h1> element on freeCodeCamp articles
        title_tag = soup.find('h1', class_='title')
        if not title_tag:
             title_tag = soup.find('h1') # Fallback if specific class is missing
        
        article_title = title_tag.get_text(strip=True) if title_tag else "scraped_article"
        print(f"Article Title Found: {article_title}")
    except Exception as e:
        print(f"Error extracting title: {e}")
        article_title = "scraped_article"

    # 4. Extract the main article content
    
    # Target the main article container. On freeCodeCamp, this often contains
    # a specific set of classes or structure. We'll look for a common wrapper.
    # We will target the main content area (often a <div> with role="main" or <article>)
    article_body_container = soup.find('div', class_='post-content')
    if not article_body_container:
        # Fallback to a broader content selector if the specific class changes
        article_body_container = soup.find('article')
    
    if not article_body_container:
        print("Could not find the main article body container. Check the website's structure.")
        return article_title, "Error: Article body not found."

    content_parts = []
    
    # Iterate through important text elements (headings and paragraphs)
    for element in article_body_container.find_all(['h2', 'h3', 'h4', 'p', 'li', 'pre']):
        text = element.get_text(strip=True)
        
        # Add extra spacing/formatting based on element type
        if element.name in ['h2', 'h3', 'h4']:
            content_parts.append(f"\n--- {text.upper()} ---\n")
        elif element.name == 'p':
            # Paragraphs get two newlines for separation
            content_parts.append(f"{text}\n\n")
        elif element.name == 'li':
            # List items get a bullet point and a newline
            content_parts.append(f"* {text}\n")
        elif element.name == 'pre':
            # Code blocks (pre) get extra borders for readability
            content_parts.append(f"\n{'='*40}\n{text}\n{'='*40}\n")
            
    # Combine all parts into a single string
    full_content = "".join(content_parts).strip()
    return article_title, full_content

def save_to_file(title, content):
    """
    Cleans the title for a safe filename and saves the content to a .txt file.
    """
    # Create a safe filename by removing illegal characters
    safe_title = re.sub(r'[\\/:*?"<>|]', '', title).strip()
    filename = f"{safe_title}.txt"
    
    # Add a header for the saved file
    output_content = f"Article Title: {title}\n"
    output_content += f"Source URL: {URL}\n"
    output_content += "=" * 50 + "\n\n"
    output_content += content
    
    try:
        # Save the content to the system
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(output_content)
        
        print(f"\nSuccessfully saved article to: {os.path.abspath(filename)}")
    except IOError as e:
        print(f"Error saving file: {e}")


if __name__ == "__main__":
    # Scrape the data
    article_title, article_content = scrape_article(URL)
    
    # Check if scraping was successful and save
    if article_title and article_content and "Error:" not in article_content:
        save_to_file(article_title, article_content)
    else:
        print("\nScraping failed or returned empty content. No file was saved.")

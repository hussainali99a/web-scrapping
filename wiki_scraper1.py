import requests
from bs4 import BeautifulSoup
import os
import re
import time

# --- CONFIGURATION ---
URL = "https://en.wikipedia.org/wiki/Artificial_intelligence"
OUTPUT_FILENAME = "artificial_intelligence_article.txt"
# Standard headers for a non-aggressive scrape
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
}
# ---------------------

def clean_filename(text):
    """Removes invalid characters for safe filename creation."""
    return re.sub(r'[\\/:*?"<>|]', '', text).strip()

def scrape_wikipedia_article(url, headers):
    """
    Fetches the Wikipedia article and extracts the main body text.
    """
    print(f"Attempting to fetch data from: {url}")
    
    try:
        # 1. Fetch the HTML content
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status() # Check for HTTP errors
    except requests.exceptions.RequestException as e:
        print(f"Error fetching URL: {e}")
        return None, "Error fetching content."

    # 2. Parse the HTML
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # 3. Extract the article title
    title_tag = soup.find('h1', id='firstHeading')
    article_title = title_tag.get_text(strip=True) if title_tag else "Artificial Intelligence Article"

    # 4. Target the main content div
    # Wikipedia content is reliably located within this structure
    content_div = soup.find('div', id='mw-content-text')
    
    if not content_div:
        return article_title, "Main content section not found."
    
    # Find the parser output inside the content div where the text lives
    parser_output = content_div.find('div', class_='mw-parser-output')
    
    if not parser_output:
        parser_output = content_div
        
    # 5. Extract text from paragraphs and relevant tags, skipping metadata/sidebars
    text_blocks = []
    
    # Iterate over all children of the main parser output that are paragraphs, lists, or headings
    for element in parser_output.find_all(['p', 'h2', 'h3', 'ul', 'ol']):
        
        # Stop before sections like "See also," "References," or "External links"
        if element.name in ['h2', 'h3'] and element.find('span', class_='mw-headline', id=re.compile(r'See_also|References|Further_reading|External_links|Notes')):
            break
            
        # Get the text
        raw_text = element.get_text()
        
        # Clean up reference markers (e.g., [1], [a]) that clutter the output
        cleaned_text = re.sub(r'\[\d+\]|\[\w\]', '', raw_text).strip()
        
        if cleaned_text:
            # Format section headings
            if element.name in ['h2', 'h3']:
                text_blocks.append(f"\n{'=' * 5} {cleaned_text.upper()} {'=' * 5}\n")
            # Format list items
            elif element.name in ['ul', 'ol']:
                 # Iterate through list items
                list_items = [re.sub(r'\[\d+\]|\[\w\]', '', li.get_text(strip=True)) for li in element.find_all('li')]
                text_blocks.append('\n' + '\n'.join([f"  - {item}" for item in list_items]) + '\n')
            # Format paragraphs
            else:
                text_blocks.append(cleaned_text + "\n")
                
    # Join all blocks into a single string
    full_text = "\n".join(text_blocks)
    return article_title, full_text

def save_to_txt(title, content, filename):
    """Saves the article title and content to a text file."""
    
    # Prepend the article title clearly
    output_content = f"--- Article Title: {title} ---\n"
    output_content += f"--- Source URL: {URL} ---\n\n"
    output_content += content

    try:
        # Create a safe, descriptive filename based on the article title
        safe_title = clean_filename(title).replace(' ', '_')
        # Use the cleaned title for the final filename
        final_filename = f"{safe_title}.txt"
        
        with open(final_filename, 'w', encoding='utf-8') as f:
            f.write(output_content)
        
        print(f"\nSuccessfully saved Wikipedia article to: {os.path.abspath(final_filename)}")
    except IOError as e:
        print(f"Error saving file: {e}")

if __name__ == "__main__":
    
    # Execute scraping function
    article_title, article_content = scrape_wikipedia_article(URL, HEADERS)
    
    # Check if scraping was successful before saving
    if article_content and not article_content.startswith("Error fetching content.") and not article_content.startswith("Main content section not found."):
        # Save the data
        save_to_txt(article_title, article_content, OUTPUT_FILENAME)
    else:
        print(f"Scraping failed: {article_content}")
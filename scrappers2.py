import pandas as pd
import requests
from io import StringIO
import sys
from bs4 import BeautifulSoup

# Ensure you have these libraries installed: pip install pandas requests beautifulsoup4 openpyxl

# The URL for the Wikipedia page
url = "https://en.wikipedia.org/wiki/List_of_largest_companies_in_the_United_States_by_revenue"
output_csv_filename = "wikipedia_companies_data.csv"
output_excel_filename = "wikipedia_companies_data.xlsx"

# --- Define the three tables we want to extract ---
TARGET_TABLES = [
    {
        "title": "Publicly Traded Companies (by Revenue)",
        # Unique column header to search for within the HTML table structure
        "header_match": "Revenue (USD millions)" 
    },
    {
        "title": "Companies by Profit",
        "header_match": "Profits (USD millions)" 
    },
    {
        "title": "Largest Private Companies",
        "header_match": "Revenue (USD billions)" 
    }
]

def scrape_wikipedia_tables(url, target_tables, csv_filename, excel_filename):
    """
    Fetches the HTML content using requests/BeautifulSoup, extracts targeted tables, 
    saves them to CSV and Excel, and displays the extracted DataFrames.
    """
    print(f"Attempting to fetch data from: {url} using BeautifulSoup...")
    
    # 1. Define a User-Agent header to mimic a web browser and avoid 403 errors
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    extracted_dfs = []

    try:
        # Fetch HTML content using requests with headers
        response = requests.get(url, headers=headers)
        response.raise_for_status() # Raise an exception for bad status codes (4xx or 5xx)
        
        # 2. Parse HTML content using BeautifulSoup
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find all table elements that typically hold data on Wikipedia ('wikitable' class)
        all_tables = soup.find_all('table', class_='wikitable')
        
        print(f"Successfully identified {len(all_tables)} tables with class 'wikitable'.")
        
        # 3. Iterate through tables, identify the target, and convert to DataFrame
        for target in target_tables:
            found_table_html = None
            
            for table_element in all_tables:
                
                # --- START OF FIX: Search specifically in the header cells (<th>) ---
                header_found = False
                # Find all header cells in the current table
                header_cells = table_element.find_all(['th', 'td']) 
                
                # Check the text content of each cell for a match, cleaning whitespace
                for cell in header_cells:
                    cleaned_text = cell.get_text().strip()
                    if target["header_match"] in cleaned_text:
                        found_table_html = table_element
                        header_found = True
                        break
                
                if header_found:
                    break
                # --- END OF FIX ---
            
            if found_table_html:
                # Use pandas.read_html on the specific table element's HTML string
                df = pd.read_html(str(found_table_html), header=0)[0] 
                
                # Clean up: remove the first column if it's redundant (e.g., 'Rank' or 'Unnamed: 0')
                # Note: We re-check the column names after pandas processes the table
                if df.columns[0] in ['Rank', 'Unnamed: 0']:
                    df = df.iloc[:, 1:]
                
                # Store the extracted DataFrame with its title
                extracted_dfs.append((target["title"], df))
                print(f"  ✅ Extracted and stored: {target['title']}")
            else:
                print(f"  ❌ Could not find table: {target['title']} using Beautiful Soup filter.")

        # --- Output Generation (CSV, Excel, Console Display) ---
        
        if not extracted_dfs:
            print("\n🛑 No data frames were successfully extracted. Exiting.")
            return

        # 4. Save to CSV file
        print(f"\nWriting data to CSV file: {csv_filename}...")
        with open(csv_filename, 'w', encoding='utf-8') as f:
            for title, df in extracted_dfs:
                f.write(f'"{title}"\n')
                df.to_csv(f, index=False, header=True)
                f.write('\n\n') 
        print(f"✨ CSV output complete: {csv_filename}")

        # 5. Save to Excel file (each table in a separate sheet)
        print(f"\nWriting data to Excel file: {excel_filename}...")
        try:
            with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
                for title, df in extracted_dfs:
                    sheet_name = title[:31] 
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
            print(f"✨ Excel output complete: {excel_filename}")
        except ImportError:
            print(f"⚠️ Skipping Excel output: 'openpyxl' library is not installed.")
        
        # 6. Display DataFrames in the console output
        print("\n--- Extracted DataFrames (Console View) ---")
        for title, df in extracted_dfs:
            print(f"\n[{title}]")
            print(df.to_string(max_rows=15, max_cols=None)) 
        print("\n-------------------------------------------")

    except requests.exceptions.HTTPError as e:
        print(f"\nAn **HTTP Error** occurred: {e}. The server denied the request (403 Forbidden).")
    except requests.exceptions.RequestException as e:
        print(f"\nA **Connection Error** occurred: {e}. Check your network connection or the URL.")
    except Exception as e:
        print(f"\nAn **unexpected error** occurred: {e}")

# --- Execute the function ---
if __name__ == "__main__":
    scrape_wikipedia_tables(url, TARGET_TABLES, output_csv_filename, output_excel_filename)

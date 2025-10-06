import pandas as pd
import requests
from io import StringIO
import sys

# Ensure you have the 'openpyxl' engine installed for Excel writing: pip install openpyxl

# The URL for the Wikipedia page
url = "https://en.wikipedia.org/wiki/List_of_largest_companies_in_the_United_States_by_revenue"
output_csv_filename = "wikipedia_companies_data.csv"
output_excel_filename = "wikipedia_companies_data.xlsx"

# --- Define the three tables we want to extract ---
TARGET_TABLES = [
    {
        "title": "Publicly Traded Companies (by Revenue)",
        "header_match": "Revenue (USD millions)" # Unique column header for this table
    },
    {
        "title": "Companies by Profit",
        "header_match": "Profits (USD millions)" # Unique column header for this table
    },
    {
        "title": "Largest Private Companies",
        "header_match": "Revenue (USD billions)" # Unique column header for this table
    }
]

def scrape_wikipedia_tables(url, target_tables, csv_filename, excel_filename):
    """
    Fetches the HTML content, extracts targeted tables, saves them to CSV and Excel,
    and displays the extracted DataFrames.
    """
    print(f"Attempting to fetch data from: {url}")
    
    # 1. Define a User-Agent header to mimic a web browser and avoid 403 errors
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    # List to store successfully extracted (title, DataFrame) pairs
    extracted_dfs = []

    try:
        # Fetch HTML content using requests with headers
        response = requests.get(url, headers=headers)
        response.raise_for_status() # Raise an exception for bad status codes (4xx or 5xx)
        
        # 2. Use pandas.read_html on the fetched content
        tables = pd.read_html(StringIO(response.text), header=0)
        
        print(f"Successfully scraped {len(tables)} potential tables.")
        
        # 3. Extract, clean, and store the targeted tables
        for target in target_tables:
            found_table = None
            for df in tables:
                # Check for the unique header match
                if any(target["header_match"] in str(col) for col in df.columns):
                    found_table = df
                    break
            
            if found_table is not None:
                # Clean up: remove the first column if it's redundant (e.g., 'Rank' or 'Unnamed: 0')
                if found_table.columns[0] in ['Rank', 'Unnamed: 0']:
                    found_table = found_table.iloc[:, 1:]
                
                # Store the extracted DataFrame with its title
                extracted_dfs.append((target["title"], found_table))
                print(f"  ✅ Extracted and stored: {target['title']}")
            else:
                print(f"  ❌ Could not find table: {target['title']}")

        # --- Output Generation ---
        
        if not extracted_dfs:
            print("\n🛑 No data frames were successfully extracted. Exiting.")
            return

        # 4. Save to CSV file (maintains the single-file, section-separated format)
        print(f"\nWriting data to CSV file: {csv_filename}...")
        with open(csv_filename, 'w', encoding='utf-8') as f:
            for title, df in extracted_dfs:
                f.write(f'"{title}"\n')
                df.to_csv(f, index=False, header=True)
                f.write('\n\n') 
        print(f"✨ CSV output complete: {csv_filename}")

        # 5. Save to Excel file (each table in a separate sheet)
        print(f"\nWriting data to Excel file: {excel_filename}...")
        with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
            for title, df in extracted_dfs:
                # Sheet names must be <= 31 characters
                sheet_name = title[:31] 
                df.to_excel(writer, sheet_name=sheet_name, index=False)
        print(f"✨ Excel output complete: {excel_filename}")
        
        # 6. Display DataFrames in the console output
        print("\n--- Extracted DataFrames (Console View) ---")
        for title, df in extracted_dfs:
            print(f"\n[{title}]")
            # Use to_string() for clean, non-truncated console output
            print(df.to_string(max_rows=15, max_cols=None)) 
        print("\n-------------------------------------------")

    except requests.exceptions.HTTPError as e:
        print(f"\nAn **HTTP Error** occurred: {e}. The server denied the request (403 Forbidden).")
        print("This usually means the server suspects automated scraping.")
    except requests.exceptions.RequestException as e:
        print(f"\nA **Connection Error** occurred: {e}. Check your network connection or the URL.")
    except ValueError:
        print("\nCould not parse HTML tables. The page structure might have changed.")
    except ImportError:
        print("\nImportError: You need to install 'openpyxl' to write to Excel.")
        print("Please run: pip install openpyxl")
    except Exception as e:
        print(f"\nAn **unexpected error** occurred: {e}")

# --- Execute the function ---
if __name__ == "__main__":
    # Note: If you encounter issues, ensure you run 'pip install openpyxl'
    scrape_wikipedia_tables(url, TARGET_TABLES, output_csv_filename, output_excel_filename)
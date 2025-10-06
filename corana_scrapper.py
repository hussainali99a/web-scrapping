import requests
from bs4 import BeautifulSoup
import pandas as pd

# URL of the Wikipedia page
url = "https://en.wikipedia.org/wiki/COVID-19_pandemic_by_country_and_territory"

# Set headers to mimic a browser request
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# Send a GET request to the URL with headers
response = requests.get(url, headers=headers)
response.raise_for_status()  # Raise an error for bad status codes

# Parse the HTML content
soup = BeautifulSoup(response.content, 'html.parser')

# Find all tables with class 'wikitable'
tables = soup.find_all('table', {'class': 'wikitable'})

# Find the correct table (usually the first sortable table)
table = None
for t in tables:
    if 'sortable' in t.get('class', []):
        table = t
        break

if table is None:
    table = tables[0] if tables else None

if table is None:
    print("Could not find the table!")
    exit()

# Initialize lists to store data
data = []
headers = []

# Extract headers - look for all header rows
all_rows = table.find_all('tr')
for row in all_rows:
    ths = row.find_all('th')
    if ths and not headers:  # Get the first row with headers
        for th in ths:
            header_text = th.get_text(strip=True)
            if header_text:  # Only add non-empty headers
                headers.append(header_text)
        if headers:
            break

print(f"Found headers: {headers}")

# Extract data rows
for row in all_rows:
    cols = row.find_all(['td', 'th'])
    
    # Skip rows that are headers or empty
    if not cols or len([c for c in cols if c.name == 'td']) == 0:
        continue
    
    row_data = []
    for col in cols:
        text = col.get_text(strip=True)
        row_data.append(text)
    
    if row_data and len(row_data) > 1:  # Only append if row has multiple columns
        data.append(row_data)

# Create a DataFrame
# Make sure the number of columns in data matches headers
if data and headers:
    # Adjust data rows to match header length
    adjusted_data = []
    for row in data:
        if len(row) >= len(headers):
            adjusted_data.append(row[:len(headers)])
        elif len(row) < len(headers):
            # Pad with empty strings if row is shorter
            adjusted_data.append(row + [''] * (len(headers) - len(row)))
    
    df = pd.DataFrame(adjusted_data, columns=headers)
else:
    print("Error: No headers or data found!")
    exit()

# Display the DataFrame
print(df.head(20))
print(f"\nTotal rows: {len(df)}")

# Optional: Save to CSV
df.to_csv('covid19_data.csv', index=False, encoding='utf-8')
print("\nData saved to 'covid19_data.csv'")

# Optional: Clean numeric columns (remove commas and convert to numbers)
numeric_columns = ['Deaths / million', 'Deaths', 'Cases']
for col in numeric_columns:
    if col in df.columns:
        df[col] = df[col].str.replace(',', '').str.replace('−', '0')
        df[col] = pd.to_numeric(df[col], errors='coerce')

# Display some statistics
print("\n--- Statistics ---")
print(df.describe())
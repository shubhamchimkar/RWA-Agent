import os
from apify_client import ApifyClient
from dotenv import load_dotenv
from bs4 import BeautifulSoup
import pandas as pd
import re

# Load environment variables
load_dotenv()

# Initialize the ApifyClient with your API token
client = ApifyClient(os.getenv("APIFY_API_TOKEN"))

# Prepare the Actor input
run_input = {
    "startUrls": [{"url": "https://app.rwa.xyz/stablecoins"}],
    "useSitemaps": False,
    "crawlerType": "playwright:adaptive",
    "includeUrlGlobs": [],
    "excludeUrlGlobs": [],
    "ignoreCanonicalUrl": False,
    "maxCrawlDepth": 0,
    "maxCrawlPages": 1,
    "initialConcurrency": 0,
    "proxyConfiguration": {"useApifyProxy": True},
    "removeElementsCssSelector": "nav, footer, script, style, noscript, svg, img[src^='data:'], .cookie-consent, .ad-banner",
    "clickElementsCssSelector": '[aria-expanded="false"]',
    "waitForSelector": "table",
    "dynamicContentWaitSecs": 15,
    "saveHtml": True,
}

print("--- Starting Scrape ---")
# Run the Actor and wait for it to finish
run = client.actor("aYG0l9s7dbB7j3gbS").call(run_input=run_input)

# Fetch and print Actor results from the run's dataset (if there are any)
print("--- Fetching Results ---")
dataset_items = client.dataset(run["defaultDatasetId"]).list_items().items

if dataset_items:
    item = dataset_items[0]
    print(f"Available keys: {item.keys()}")
    html_content = item.get("html", "") or item.get("pageContent", "") or item.get("text", "")
    
    print(f"URL: {item['url']}")
    print("Parsing HTML...")
    
    soup = BeautifulSoup(html_content, 'html.parser')
    tables = soup.find_all('table')
    print(f"Found {len(tables)} tables.")
    
    # Heuristic: Select the table with the most rows
    best_table = None
    max_rows = -1
    
    for i, table in enumerate(tables):
        rows = table.find_all('tr')
        num_rows = len(rows)
        print(f"Table {i+1}: {num_rows} rows")
        if num_rows > max_rows:
            max_rows = num_rows
            best_table = table
            
    if best_table:
        print(f"\nSelected table with {max_rows} rows.")
        df_list = pd.read_html(str(best_table))
        df = df_list[0]
        
        # Define cleaning functions
        def clean_header(header):
            header = str(header).replace('Login to Unlock', '')
            header = header.strip()
            return header

        def clean_cell(cell):
            if isinstance(cell, str):
                cell = cell.replace('Login to Unlock', '')
                # Remove arrow symbols (solid and hollow) and other potential artifacts
                cell = re.sub(r'[▲▼△▽▴▾▵▿]', '', cell)
                return cell.strip()
            return cell

        # Debug: Print character codes for the first few 'Price' values BEFORE cleaning
        print("\n--- DEBUG: Inspecting 'Price' column character codes (Before Cleaning) ---")
        if 'Price' in df.columns:
            for val in df['Price'].head(5):
                print(f"Value: '{val}'")
                for char in str(val):
                    print(f"  Char: '{char}' Code: {ord(char)}")
        
        # Apply cleaning
        df = df.applymap(clean_cell)
        df.columns = [clean_header(col) for col in df.columns]
        
        # Debug: Print character codes for the first few 'Price' values AFTER cleaning
        print("\n--- DEBUG: Inspecting 'Price' column character codes (After Cleaning) ---")
        if 'Price' in df.columns:
            for val in df['Price'].head(5):
                print(f"Value: '{val}'")
                for char in str(val):
                    print(f"  Char: '{char}' Code: {ord(char)}")

        print("\n--- Data Quality Report ---")
        print(f"Total Rows: {len(df)}")
        print(f"Total Columns: {len(df.columns)}")
        print("\nNon-Null Counts per Column:")
        print(df.count())
        
    else:
        print("No suitable table found.")
else:
    print("No data returned from Apify.")

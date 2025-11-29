import os
import re
import io
import pandas as pd
from apify_client import ApifyClient
from bs4 import BeautifulSoup
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def clean_header(header):
    """Clean table header by removing noise and stripping whitespace."""
    header = str(header).replace('Login to Unlock', '')
    return header.strip()

def clean_cell(cell):
    """Clean table cell by removing noise and special characters."""
    if isinstance(cell, str):
        cell = cell.replace('Login to Unlock', '')
        # Remove arrow symbols (solid and hollow) and other potential artifacts
        # We include a wide range of triangle/arrow characters
        cell = re.sub(r'[▲▼△▽▴▾▵▿]', '', cell)
        return cell.strip()
    return cell

def scrape_rwa_data(url, output_file):
    """Scrape data from a given RWA.xyz URL and save to CSV."""
    print(f"--- Scraping {url} ---")
    
    token = os.getenv("APIFY_API_TOKEN")
    if not token:
        print("Error: APIFY_API_TOKEN not found.")
        return

    client = ApifyClient(token)
    
    run_input = {
        "startUrls": [{"url": url}],
        "useSitemaps": False,
        "crawlerType": "playwright:adaptive",
        "proxyConfiguration": {"useApifyProxy": True},
        "removeElementsCssSelector": "nav, footer, script, style, noscript, svg, img[src^='data:'], .cookie-consent, .ad-banner",
        "clickElementsCssSelector": '[aria-expanded="false"]',
        "waitForSelector": "table",
        "dynamicContentWaitSecs": 30,
        "saveHtml": True,
        "htmlTransformer": "none",
    }
    
    print("Running Apify Actor...")
    # Website Content Crawler Actor ID: aYG0l9s7dbB7j3gbS
    run = client.actor("aYG0l9s7dbB7j3gbS").call(run_input=run_input)
    
    print("Fetching results...")
    dataset_items = client.dataset(run["defaultDatasetId"]).list_items().items
    
    if not dataset_items:
        print(f"No data returned for {url}")
        return

    item = dataset_items[0]
    html_content = item.get("html", "")
    
    if not html_content:
        print(f"No HTML content found for {url}")
        return

    print(f"HTML content length: {len(html_content)}")
    print("Parsing HTML...")
    soup = BeautifulSoup(html_content, 'html.parser')
    tables = soup.find_all('table')
    
    if not tables:
        print(f"No tables found on {url}")
        return

    print(f"Found {len(tables)} tables. Selecting the best one...")
    
    # Heuristic: Select the table with the most rows
    best_df = None
    max_rows = -1
    
    for i, table in enumerate(tables):
        try:
            # Use pandas to parse the table
            # Wrap HTML string in StringIO to avoid FutureWarning
            df_list = pd.read_html(io.StringIO(str(table)))
            if df_list:
                df = df_list[0]
                print(f"Table {i+1}: {len(df)} rows, Columns: {len(df.columns)}")
                if len(df) > max_rows:
                    max_rows = len(df)
                    best_df = df
        except Exception as e:
            print(f"Error parsing table {i+1}: {e}")
            
    if best_df is not None:
        print(f"Selected table with {max_rows} rows.")
        
        # Apply cleaning
        print("Cleaning data...")
        best_df = best_df.map(clean_cell)
        best_df.columns = [clean_header(col) for col in best_df.columns]
        
        # Save to CSV
        best_df.to_csv(output_file, index=False)
        print(f"Successfully saved cleaned data to {output_file}")
        
        # Data Quality Check
        print("\nData Quality Report:")
        print(f"Rows: {len(best_df)}")
        print(f"Columns: {len(best_df.columns)}")
        print(best_df.count())
        
        print("\n--- Full Data ---")
        pd.set_option('display.max_rows', None)
        pd.set_option('display.max_columns', None)
        pd.set_option('display.width', 10000)
        pd.set_option('display.max_colwidth', None)
        print(best_df.to_string(index=False))
    else:
        print(f"No suitable table found on {url}")

if __name__ == "__main__":
    # Scrape Stablecoins
    scrape_rwa_data("https://app.rwa.xyz/stablecoins", "stablecoins_data.csv")
    
    # Scrape Stocks (Treasuries)
    # Note: The URL might be /treasuries or /stocks. Trying /stocks first as per plan.
    scrape_rwa_data("https://app.rwa.xyz/stocks", "stocks_data.csv")

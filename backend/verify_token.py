import os
from apify_client import ApifyClient
from dotenv import load_dotenv

load_dotenv()

token = os.environ.get("APIFY_API_TOKEN")
print(f"Token from env: {token}")

if not token:
    raise ValueError("APIFY_API_TOKEN not found in environment variables.")

client = ApifyClient(token)

try:
    me = client.user().get()
    print(f"User: {me['username']}")
    
    print("Trying to run actor...")
    run_input = {
        "startUrls": [{ "url": "https://app.rwa.xyz/stablecoins" }],
        "useSitemaps": False,
        "respectRobotsTxtFile": True,
        "crawlerType": "playwright:adaptive",
        "maxCrawlDepth": 1,
        "maxCrawlPages": 1,
    }
    run = client.actor("aYG0l9s7dbB7j3gbS").call(run_input=run_input)
    print(f"Run started: {run['id']}")

except Exception as e:
    print(f"Error: {e}")

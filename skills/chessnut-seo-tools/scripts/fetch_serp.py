import os
import sys
import json
import urllib.request

def fetch_serp(query):
    api_key = os.environ.get("SERPAPI_KEY", "56b362d43953ae645bfbc6a704a27645ec40485b9dfead0a95b3bb39135daeb8")
    query_encoded = urllib.parse.quote(query)
    url = f"https://serpapi.com/search.json?engine=google&q={query_encoded}&api_key={api_key}"
    
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            
            print(f"\n--- SERP Results for: '{query}' ---")
            
            ads = data.get("ads", [])
            if ads:
                print("\n💰 Sponsored Ads Found:")
                for i, ad in enumerate(ads[:3]):
                    print(f"  {i+1}. {ad.get('title')} ({ad.get('link')})")
            
            organic = data.get("organic_results", [])
            print("\n📈 Organic Rankings (Top 5):")
            for result in organic[:5]:
                print(f"  #{result.get('position')}: {result.get('title')}")
                print(f"      {result.get('link')}")
                
    except Exception as e:
        print(f"Error fetching from SerpApi: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 fetch_serp.py <search_query>")
        sys.exit(1)
    fetch_serp(sys.argv[1])

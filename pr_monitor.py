#!/usr/bin/env python3
"""
PR Brand Monitor - Auto-scrapes SERP for recent brand mentions (especially negative queries).
Uses existing SerpApi credentials.
"""
import os
import requests
import json
from datetime import datetime, timedelta

SERP_API_KEY = "56b362d43953ae645bfbc6a704a27645ec40485b9dfead0a95b3bb39135daeb8"
BRAND = "chessnut"

# Queries to track recent discussions and potential issues
QUERIES = [
    f'site:reddit.com "{BRAND}"',
    f'site:youtube.com "{BRAND} review"',
    f'"{BRAND}" (issue OR problem OR scam OR broken OR worst)'
]

def search_mentions():
    alerts = []
    
    print(f"📊 Running PR Monitor for: {BRAND}")
    for query in QUERIES:
        params = {
            "engine": "google",
            "q": query,
            "hl": "en",
            "gl": "us",
            "tbs": "qdr:w", # Past week only to keep it fresh
            "num": 5,
            "api_key": SERP_API_KEY
        }
        
        try:
            response = requests.get("https://serpapi.com/search", params=params, timeout=30)
            data = response.json()
            
            if 'organic_results' in data:
                alerts.append(f"\n🔍 Query: [{query}]")
                for item in data['organic_results']:
                    title = item.get('title', '')
                    link = item.get('link', '')
                    # Simple heuristic: Flag if negative words are in the title
                    is_flagged = any(bad_word in title.lower() for bad_word in ['issue', 'problem', 'scam', 'broken', 'terrible', 'worst', 'bad', "don't buy", 'sucks'])
                    
                    flag_icon = "⚠️" if is_flagged else "💬"
                    alerts.append(f"{flag_icon} {title[:60]}... \n   {link}")
                    
        except Exception as e:
            alerts.append(f"Error checking {query}: {str(e)}")
            
    return "\n".join(alerts)

if __name__ == "__main__":
    report = search_mentions()
    print("====================================")
    print(f"🚨 Daily PR & Brand Monitor Report 🚨")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d')}")
    print("====================================")
    print(report)

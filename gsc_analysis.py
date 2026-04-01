import os
import requests
from google.oauth2 import service_account
from googleapiclient.discovery import build

KEY_FILE = '/root/.openclaw/workspace/google-credentials.json'

print("=== GSC Top Queries for chessnutech.com ===\n")

try:
    credentials = service_account.Credentials.from_service_account_file(KEY_FILE)
    scoped = credentials.with_scopes(['https://www.googleapis.com/auth/webmasters.readonly'])
    service = build('webmasters', 'v3', credentials=scoped)
    
    request = {
        'startDate': '2026-01-01',
        'endDate': '2026-02-05',
        'dimensions': ['query'],
        'rowLimit': 20
    }
    
    response = service.searchanalytics().query(siteUrl='sc-domain:chessnutech.com', body=request).execute()
    
    print(f"{'Keyword':<35} | {'Clicks':<8} | {'Impr':<8} | {'CTR':<6} | {'Pos':<6}")
    print("-" * 75)
    
    for row in response.get('rows', []):
        query = row['keys'][0][:35]
        clicks = row['clicks']
        impr = row['impressions']
        ctr = f"{row['ctr']*100:.1f}%"
        pos = f"{row['position']:.1f}"
        print(f"{query:<35} | {clicks:<8} | {impr:<8} | {ctr:<6} | {pos}")
        
except Exception as e:
    print(f"Error: {e}")
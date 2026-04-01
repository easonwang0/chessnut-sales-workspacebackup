import os
import requests

# 配置
KEY_FILE = '/root/.openclaw/workspace/google-credentials.json'
PROPERTY_ID = '270831849'
BRAVE_API_KEY = "BSA_G34eU7wphU_R7_1yxLIhUsbHqnd"
SERP_API_KEY = "56b362d43953ae645bfbc6a704a27645ec40485b9dfead0a95b3bb39135daeb8"

print("=== API 连接测试 ===\n")

# 1. 测试 Brave Search
print("1. Brave Search...")
try:
    r = requests.get("https://api.search.brave.com/res/v1/web/search", 
        headers={"Accept": "application/json", "X-Subscription-Token": BRAVE_API_KEY},
        params={"q": "test", "count": 1})
    if r.status_code == 200:
        print("   ✅ Brave Search OK\n")
    else:
        print(f"   ❌ Brave Search Failed: {r.status_code}\n")
except Exception as e:
    print(f"   ❌ Brave Error: {e}\n")

# 2. 测试 GA4
print("2. GA4...")
try:
    from google.analytics.data_v1beta import BetaAnalyticsDataClient
    client = BetaAnalyticsDataClient.from_service_account_file(KEY_FILE)
    print("   ✅ GA4 API Connected\n")
except Exception as e:
    print(f"   ❌ GA4 Error: {e}\n")

# 3. 测试 GSC
print("3. Google Search Console...")
try:
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    credentials = service_account.Credentials.from_service_account_file(KEY_FILE)
    scoped = credentials.with_scopes(['https://www.googleapis.com/auth/webmasters.readonly'])
    service = build('webmasters', 'v3', credentials=scoped)
    sites = service.sites().list().execute()
    print(f"   ✅ GSC OK - Found {len(sites.get('siteEntry', []))} sites\n")
except Exception as e:
    print(f"   ❌ GSC Error: {e}\n")

# 4. 测试 SerpApi
print("4. SerpApi...")
try:
    r = requests.get("https://serpapi.com/search", params={
        "engine": "google",
        "q": "test",
        "api_key": SERP_API_KEY
    })
    if r.status_code == 200:
        print("   ✅ SerpApi OK\n")
    else:
        print(f"   ❌ SerpApi Failed: {r.status_code}\n")
except Exception as e:
    print(f"   ❌ SerpApi Error: {e}\n")

print("=== 测试完成 ===")
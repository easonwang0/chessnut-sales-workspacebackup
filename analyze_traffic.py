#!/usr/bin/env python3
from google.oauth2 import service_account
from googleapiclient.discovery import build

KEY_FILE = '/root/.openclaw/workspace/google-credentials.json'
PROPERTY_ID = '270831849'

credentials = service_account.Credentials.from_service_account_file(
    KEY_FILE,
    scopes=['https://www.googleapis.com/auth/analytics.readonly']
)
analytics = build('analyticsdata', 'v1beta', credentials=credentials)

# 1. 按天汇总每日流量
print("=" * 60)
print("📊 每日总流量 (2.1 - 2.11)")
print("=" * 60)

daily_response = analytics.properties().runReport(
    property=f'properties/{PROPERTY_ID}',
    body={
        'dateRanges': [{'startDate': '2026-02-01', 'endDate': '2026-02-11'}],
        'dimensions': [{'name': 'date'}],
        'metrics': [{'name': 'activeUsers'}, {'name': 'sessions'}]
    }
).execute()

print(f"{'日期':<12} | {'用户数':<10} | {'会话数':<10}")
print("-" * 40)
for row in daily_response.get('rows', []):
    date = row['dimensionValues'][0]['value']
    users = row['metricValues'][0]['value']
    sessions = row['metricValues'][1]['value']
    print(f"{date:<12} | {users:<10} | {sessions:<10}")

# 2. 流量来源对比 (10号 vs 11号)
print("\n" + "=" * 60)
print("🔍 流量来源对比 (2月10日 vs 2月11日)")
print("=" * 60)

for date in ['2026-02-10', '2026-02-11']:
    print(f"\n📅 {date}:")
    source_response = analytics.properties().runReport(
        property=f'properties/{PROPERTY_ID}',
        body={
            'dateRanges': [{'startDate': date, 'endDate': date}],
            'dimensions': [{'name': 'sessionSource'}, {'name': 'sessionMedium'}],
            'metrics': [{'name': 'sessions'}],
            'limit': 15
        }
    ).execute()
    
    print(f"{'来源':<25} | {'介质':<15} | {'会话数':<8}")
    print("-" * 50)
    for row in source_response.get('rows', [])[:15]:
        source = row['dimensionValues'][0]['value'][:25]
        medium = row['dimensionValues'][1]['value'][:15]
        sessions = row['metricValues'][0]['value']
        print(f"{source:<25} | {medium:<15} | {sessions:<8}")

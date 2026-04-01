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

# 1. 每日流量 (2.1 - 3.8)
print("=" * 60)
print("📊 每日总流量 (2026-02-01 - 2026-03-08)")
print("=" * 60)

try:
    daily_response = analytics.properties().runReport(
        property=f'properties/{PROPERTY_ID}',
        body={
            'dateRanges': [{'startDate': '2026-02-01', 'endDate': '2026-03-08'}],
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

except Exception as e:
    print(f"Error fetching daily data: {e}")

# 2. 流量来源汇总 (Top Sources)
print("\n" + "=" * 60)
print("🔍 流量来源汇总 (Top 20)")
print("=" * 60)

try:
    source_response = analytics.properties().runReport(
        property=f'properties/{PROPERTY_ID}',
        body={
            'dateRanges': [{'startDate': '2026-02-01', 'endDate': '2026-03-08'}],
            'dimensions': [{'name': 'sessionSource'}, {'name': 'sessionMedium'}],
            'metrics': [{'name': 'sessions'}, {'name': 'activeUsers'}],
            'orderBys': [{'metric': {'metricName': 'sessions'}, 'desc': True}],
            'limit': 20
        }
    ).execute()

    print(f"{'来源':<25} | {'介质':<15} | {'会话数':<8} | {'用户数':<8}")
    print("-" * 65)
    for row in source_response.get('rows', []):
        source = row['dimensionValues'][0]['value'][:25]
        medium = row['dimensionValues'][1]['value'][:15]
        sessions = row['metricValues'][0]['value']
        users = row['metricValues'][1]['value']
        print(f"{source:<25} | {medium:<15} | {sessions:<8} | {users:<8}")

except Exception as e:
    print(f"Error fetching source data: {e}")

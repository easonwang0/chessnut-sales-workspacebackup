import os
import argparse
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import DateRange, Metric, RunReportRequest

def fetch_data(days=7):
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "/root/.openclaw/workspace/google-credentials.json"
    property_id = "270831849"
    client = BetaAnalyticsDataClient()
    
    start_date = f"{days}daysAgo"
    request = RunReportRequest(
        property=f"properties/{property_id}",
        metrics=[Metric(name="activeUsers"), Metric(name="sessions"), Metric(name="bounceRate")],
        date_ranges=[DateRange(start_date=start_date, end_date="today")],
    )
    
    try:
        response = client.run_report(request)
        print(f"--- GA4 Report (Last {days} days) ---")
        for row in response.rows:
            print(f"Active Users: {row.metric_values[0].value}")
            print(f"Sessions: {row.metric_values[1].value}")
            print(f"Bounce Rate: {round(float(row.metric_values[2].value)*100, 2)}%")
    except Exception as e:
        print(f"Error fetching GA4 data: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=7, help="Number of days to fetch")
    args = parser.parse_args()
    fetch_data(args.days)

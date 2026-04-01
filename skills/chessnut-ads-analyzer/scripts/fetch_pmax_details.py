import sys
import yaml
from google.ads.googleads.client import GoogleAdsClient

def fetch_summary(days="LAST_7_DAYS"):
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    try:
        googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
        ga_service = googleads_client.get_service("GoogleAdsService")
        customer_id = "2000510629"
        
        query = f"""
            SELECT
                campaign.name,
                metrics.clicks,
                metrics.impressions,
                metrics.cost_micros,
                metrics.conversions,
                metrics.conversions_value
            FROM campaign
            WHERE segments.date DURING {days}
            AND metrics.cost_micros > 0
            ORDER BY metrics.cost_micros DESC
            LIMIT 50
        """
        
        request = googleads_client.get_type("SearchGoogleAdsRequest")
        request.customer_id = customer_id
        request.query = query
        
        response = ga_service.search(request=request)
        print(f"\n--- Google Ads Campaign Details ({days}) ---")
        for row in response:
            campaign = row.campaign.name
            
            if "Sales-Performance Max" not in campaign and "Performance Max-25.2.25" not in campaign and "Sales-Search" not in campaign:
                continue
                
            clicks = row.metrics.clicks
            cost = row.metrics.cost_micros / 1000000
            conv = row.metrics.conversions
            value = row.metrics.conversions_value
            
            roas = (value / cost) if cost > 0 else 0
            cpa = (cost / conv) if conv > 0 else 0
            
            print(f"[{campaign}]")
            print(f"  Spend: ${cost:.2f} | Clicks: {clicks}")
            print(f"  Conv: {conv:.1f} | ROAS: {roas:.2f} | CPA: ${cpa:.2f}")
            print("-" * 40)
            
    except Exception as e:
        print(f"Failed to fetch Google Ads data: {e}")

if __name__ == "__main__":
    fetch_summary()

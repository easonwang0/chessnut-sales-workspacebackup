import sys
import yaml
from google.ads.googleads.client import GoogleAdsClient

def fetch_campaign(campaign_name, days="LAST_30_DAYS"):
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"
    
    query = f"""
        SELECT
            campaign.name,
            campaign.status,
            segments.date,
            metrics.clicks,
            metrics.impressions,
            metrics.cost_micros,
            metrics.conversions,
            metrics.conversions_value
        FROM campaign
        WHERE segments.date DURING {days}
        AND campaign.name = '{campaign_name}'
        ORDER BY segments.date DESC
    """
    request = googleads_client.get_type("SearchGoogleAdsRequest")
    request.customer_id = customer_id
    request.query = query
    response = ga_service.search(request=request)
    
    daily = []
    for row in response:
        daily.append({
            "date": row.segments.date,
            "imp": row.metrics.impressions,
            "clicks": row.metrics.clicks,
            "cost": row.metrics.cost_micros / 1000000,
            "conv": row.metrics.conversions,
            "value": row.metrics.conversions_value
        })
    
    total_imp = sum(d["imp"] for d in daily)
    total_clicks = sum(d["clicks"] for d in daily)
    total_cost = sum(d["cost"] for d in daily)
    total_conv = sum(d["conv"] for d in daily)
    total_value = sum(d["value"] for d in daily)
    
    ctr = (total_clicks / total_imp * 100) if total_imp > 0 else 0
    roas = (total_value / total_cost) if total_cost > 0 else 0
    cpa = (total_cost / total_conv) if total_conv > 0 else 0
    
    print(f"\n{'='*55}")
    print(f"Campaign: {campaign_name}")
    print(f"Period: {days}")
    print(f"  Impressions: {total_imp:,}")
    print(f"  Clicks: {total_clicks:,}")
    print(f"  CTR: {ctr:.2f}%")
    print(f"  Spend: ${total_cost:.2f}")
    print(f"  Conversions: {total_conv:.1f}")
    print(f"  Conv Value: ${total_value:.2f}")
    print(f"  ROAS: {roas:.2f}x")
    print(f"  CPA: ${cpa:.2f}")

# Fetch the older competitor campaign
fetch_campaign("Sales-Search-AR-11-19-竞品关键词", "LAST_30_DAYS")
fetch_campaign("Sales-Search-AR-11-19-竞品关键词", "LAST_7_DAYS")

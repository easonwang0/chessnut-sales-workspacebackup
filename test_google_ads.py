import sys
import yaml
from google.ads.googleads.client import GoogleAdsClient

yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
try:
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"
    
    query = """
        SELECT
            campaign.name,
            metrics.clicks,
            metrics.cost_micros
        FROM campaign
        WHERE segments.date DURING LAST_7_DAYS
        ORDER BY metrics.cost_micros DESC
        LIMIT 5
    """
    
    request = googleads_client.get_type("SearchGoogleAdsRequest")
    request.customer_id = customer_id
    request.query = query
    
    response = ga_service.search(request=request)
    print("\n--- Recent Ad Spend Data ---")
    for row in response:
        print(f"[{row.campaign.name}] Clicks: {row.metrics.clicks} | Spend: ${row.metrics.cost_micros / 1000000:.2f}")
except Exception as e:
    import traceback
    traceback.print_exc()

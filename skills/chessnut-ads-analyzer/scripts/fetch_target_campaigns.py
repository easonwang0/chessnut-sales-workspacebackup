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
    
    return {
        "name": campaign_name,
        "daily": daily,
        "total_imp": total_imp,
        "total_clicks": total_clicks,
        "total_cost": total_cost,
        "total_conv": total_conv,
        "total_value": total_value
    }

campaigns = [
    "Sales-Search-NonBrand-HighIntent",
    "Sales-Search-Competitors"
]

for name in campaigns:
    for period in ["LAST_30_DAYS", "LAST_7_DAYS", "LAST_14_DAYS"]:
        try:
            data = fetch_campaign(name, period)
            ctr = (data["total_clicks"] / data["total_imp"] * 100) if data["total_imp"] > 0 else 0
            roas = (data["total_value"] / data["total_cost"]) if data["total_cost"] > 0 else 0
            cpa = (data["total_cost"] / data["total_conv"]) if data["total_conv"] > 0 else 0
            
            print(f"\n{'='*55}")
            print(f"Campaign: {name}")
            print(f"Period: {period}")
            print(f"  Impressions: {data['total_imp']:,}")
            print(f"  Clicks: {data['total_clicks']:,}")
            print(f"  CTR: {ctr:.2f}%")
            print(f"  Spend: ${data['total_cost']:.2f}")
            print(f"  Conversions: {data['total_conv']:.1f}")
            print(f"  Conv Value: ${data['total_value']:.2f}")
            print(f"  ROAS: {roas:.2f}x")
            print(f"  CPA: ${cpa:.2f}")
            
            if data["daily"]:
                print(f"\n  Daily breakdown:")
                for d in sorted(data["daily"], key=lambda x: x["date"], reverse=True):
                    d_ctr = (d["clicks"] / d["imp"] * 100) if d["imp"] > 0 else 0
                    d_roas = (d["value"] / d["cost"]) if d["cost"] > 0 else 0
                    print(f"    {d['date']}: imp={d['imp']}, clicks={d['clicks']}, CTR={d_ctr:.1f}%, cost=${d['cost']:.2f}, conv={d['conv']:.1f}, value=${d['value']:.2f}, ROAS={d_roas:.1f}x")
        except Exception as e:
            print(f"Error for {name} ({period}): {e}")

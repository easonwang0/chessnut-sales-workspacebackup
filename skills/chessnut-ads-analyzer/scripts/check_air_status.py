import yaml
from google.ads.googleads.client import GoogleAdsClient

def main():
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"

    # Check all campaigns with Air in the name
    query = """
        SELECT
            campaign.name,
            campaign.status,
            campaign.bidding_strategy_type,
            campaign.campaign_budget,
            metrics.cost_micros,
            metrics.clicks,
            metrics.conversions,
            metrics.conversions_value,
            segments.date
        FROM campaign
        WHERE segments.date BETWEEN '2026-04-17' AND '2026-04-23'
        AND campaign.name LIKE '%Air%'
        AND campaign.status != 'REMOVED'
        ORDER BY campaign.name
    """

    request = googleads_client.get_type("SearchGoogleAdsRequest")
    request.customer_id = customer_id
    request.query = query
    response = ga_service.search(request)

    from collections import defaultdict
    campaign_data = defaultdict(lambda: {"status": "", "spend": 0, "conv": 0, "conv_val": 0, "clicks": 0})

    for row in response:
        name = row.campaign.name
        d = campaign_data[name]
        d["status"] = row.campaign.status.name
        d["spend"] += row.metrics.cost_micros / 1_000_000
        d["conv"] += row.metrics.conversions
        d["conv_val"] += row.metrics.conversions_value
        d["clicks"] += row.metrics.clicks

    print("=" * 90)
    print("🔍 Air/Air+ 相关 Campaign 状态")
    print("=" * 90)
    print(f"{'Campaign':<50} {'Status':<12} {'Spend':>8} {'Conv':>6} {'ROAS':>7}")
    print("-" * 90)

    for name, d in sorted(campaign_data.items()):
        roas = d["conv_val"] / d["spend"] if d["spend"] > 0 else 0
        print(f"{name:<50} {d['status']:<12} ${d['spend']:>6.0f}  {d['conv']:>5.1f}  {roas:>5.1f}x")

    # Check if there are new Air campaigns (the migrated ones)
    print("\n" + "=" * 90)
    print("检查是否有新建的 Air Campaign（迁移版）")
    print("=" * 90)

    query2 = """
        SELECT
            campaign.name,
            campaign.status,
            campaign.id
        FROM campaign
        WHERE campaign.name LIKE '%Air%'
        AND campaign.status != 'REMOVED'
        ORDER BY campaign.name
    """

    request2 = googleads_client.get_type("SearchGoogleAdsRequest")
    request2.customer_id = customer_id
    request2.query = query2
    response2 = ga_service.search(request2)

    for row in response2:
        print(f"  {row.campaign.name} — {row.campaign.status.name} — ID: {row.campaign.id}")

    # Also check Go campaign status
    print("\n" + "=" * 90)
    print("检查 Go Campaign 状态（参考）")
    print("=" * 90)

    query3 = """
        SELECT
            campaign.name,
            campaign.status,
            metrics.cost_micros,
            metrics.conversions,
            metrics.conversions_value
        FROM campaign
        WHERE segments.date BETWEEN '2026-04-17' AND '2026-04-23'
        AND campaign.name LIKE '%Go%'
        AND campaign.status != 'REMOVED'
    """

    request3 = googleads_client.get_type("SearchGoogleAdsRequest")
    request3.customer_id = customer_id
    request3.query = query3
    response3 = ga_service.search(request3)

    for row in response3:
        spend = row.metrics.cost_micros / 1_000_000
        roas = row.metrics.conversions_value / spend if spend > 0 else 0
        print(f"  {row.campaign.name} — {row.campaign.status.name} — Spend: ${spend:.0f} — ROAS: {roas:.1f}x")

if __name__ == "__main__":
    main()

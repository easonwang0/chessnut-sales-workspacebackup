import yaml
from google.ads.googleads.client import GoogleAdsClient

def main():
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"

    # Pull campaign bidding strategy + last 7 days performance
    query = """
        SELECT
            campaign.name,
            campaign.status,
            campaign.bidding_strategy_type,
            campaign.campaign_budget,
            campaign_budget.amount_micros,
            metrics.clicks,
            metrics.impressions,
            metrics.cost_micros,
            metrics.conversions,
            metrics.conversions_value,
            metrics.average_cpc
        FROM campaign
        WHERE segments.date DURING LAST_7_DAYS
        AND metrics.cost_micros > 0
        AND campaign.status != 'REMOVED'
        ORDER BY metrics.cost_micros DESC
    """

    request = googleads_client.get_type("SearchGoogleAdsRequest")
    request.customer_id = customer_id
    request.query = query

    response = ga_service.search(request=request)

    print("=" * 90)
    print(f"{'Campaign':<45} {'Type':<15} {'Budget':>10} {'Spend':>10} {'ROAS':>8} {'Conv':>6}")
    print("=" * 90)

    for row in response:
        name = row.campaign.name
        bidding_type = row.campaign.bidding_strategy_type.name
        budget_micros = row.campaign_budget.amount_micros if row.campaign_budget else 0
        budget_daily = budget_micros / 1_000_000
        spend = row.metrics.cost_micros / 1_000_000
        conv_val = row.metrics.conversions_value
        conv = row.metrics.conversions
        roas = conv_val / spend if spend > 0 else 0

        print(f"{name:<45} {bidding_type:<15} ${budget_daily:>8.0f} ${spend:>8.0f} {roas:>7.1f}x {conv:>5.1f}")

    print()

    # Now pull tROAS target specifically
    query2 = """
        SELECT
            campaign.name,
            campaign.bidding_strategy_type,
            campaign_optimization_status
        FROM campaign
        WHERE campaign.status != 'REMOVED'
    """

    # Better: pull from campaign_bidding_strategy if exists
    # Actually tROAS target is on the bidding strategy, let's try:
    query3 = """
        SELECT
            campaign.name,
            campaign.bidding_strategy_type,
            segments.date,
            metrics.conversions_value,
            metrics.cost_micros,
            metrics.conversions
        FROM campaign
        WHERE segments.date DURING LAST_7_DAYS
        AND metrics.cost_micros > 0
        AND campaign.status != 'REMOVED'
        ORDER BY campaign.name, segments.date
    """

    request3 = googleads_client.get_type("SearchGoogleAdsRequest")
    request3.customer_id = customer_id
    request3.query = query3

    response3 = ga_service.search(request3)

    # Aggregate by campaign
    from collections import defaultdict
    daily_data = defaultdict(lambda: {"spend": 0, "conv_val": 0, "conv": 0, "days": 0})

    for row in response3:
        name = row.campaign.name
        spend = row.metrics.cost_micros / 1_000_000
        conv_val = row.metrics.conversions_value
        conv = row.metrics.conversions
        daily_data[name]["spend"] += spend
        daily_data[name]["conv_val"] += conv_val
        daily_data[name]["conv"] += conv
        daily_data[name]["days"] += 1

    print("=" * 90)
    print("7-Day Totals (sorted by ROAS desc)")
    print("=" * 90)
    print(f"{'Campaign':<45} {'Spend':>10} {'Conv Val':>10} {'ROAS':>8} {'Conv':>6}")
    print("-" * 90)

    sorted_campaigns = sorted(daily_data.items(), key=lambda x: x[1]["conv_val"]/x[1]["spend"] if x[1]["spend"]>0 else 0, reverse=True)

    for name, d in sorted_campaigns:
        roas = d["conv_val"] / d["spend"] if d["spend"] > 0 else 0
        print(f"{name:<45} ${d['spend']:>8.0f} ${d['conv_val']:>8.0f} {roas:>7.1f}x {d['conv']:>5.1f}")

if __name__ == "__main__":
    main()

import yaml
from google.ads.googleads.client import GoogleAdsClient
from collections import defaultdict

def main():
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"

    # Last 30 days daily data
    query = """
        SELECT
            campaign.name,
            segments.date,
            metrics.clicks,
            metrics.impressions,
            metrics.cost_micros,
            metrics.conversions,
            metrics.conversions_value,
            metrics.average_cpc
        FROM campaign
        WHERE segments.date DURING LAST_30_DAYS
        AND metrics.cost_micros > 0
        AND campaign.status != 'REMOVED'
        ORDER BY campaign.name, segments.date
    """

    request = googleads_client.get_type("SearchGoogleAdsRequest")
    request.customer_id = customer_id
    request.query = query

    response = ga_service.search(request)

    # Aggregate by campaign: weekly buckets
    campaign_data = defaultdict(lambda: defaultdict(lambda: {"spend": 0, "conv_val": 0, "conv": 0, "clicks": 0, "impressions": 0, "days": 0}))

    for row in response:
        name = row.campaign.name
        row_date = row.segments.date
        # Week bucket
        from datetime import date as dt_date
        if hasattr(row_date, 'year'):
            row_dt = dt_date(row_date.year, row_date.month, row_date.day)
        else:
            # string format YYYY-MM-DD
            parts = str(row_date).split('-')
            row_dt = dt_date(int(parts[0]), int(parts[1]), int(parts[2]))
        today = dt_date(2026, 4, 24)
        days_ago = (today - row_dt).days
        if days_ago <= 7:
            week = "W1 (最近7天)"
        elif days_ago <= 14:
            week = "W2 (8-14天前)"
        elif days_ago <= 21:
            week = "W3 (15-21天前)"
        else:
            week = "W4 (22-28天前)"

        spend = row.metrics.cost_micros / 1_000_000
        conv_val = row.metrics.conversions_value
        conv = row.metrics.conversions
        clicks = row.metrics.clicks
        impressions = row.metrics.impressions

        d = campaign_data[name][week]
        d["spend"] += spend
        d["conv_val"] += conv_val
        d["conv"] += conv
        d["clicks"] += clicks
        d["impressions"] += impressions
        d["days"] += 1

    # Print weekly comparison for top spenders
    print("=" * 110)
    print("30-Day Weekly Trend (Top 15 by spend)")
    print("=" * 110)

    # Sort by total spend
    sorted_campaigns = sorted(
        campaign_data.items(),
        key=lambda x: sum(v["spend"] for v in x[1].values()),
        reverse=True
    )[:15]

    for name, weeks in sorted_campaigns:
        print(f"\n📊 {name}")
        print(f"  {'Week':<20} {'Spend':>8} {'ConvVal':>10} {'ROAS':>8} {'Conv':>6} {'CPC':>6}")
        print("  " + "-" * 65)
        for week in ["W4 (22-28天前)", "W3 (15-21天前)", "W2 (8-14天前)", "W1 (最近7天)"]:
            if week in weeks:
                d = weeks[week]
                roas = d["conv_val"] / d["spend"] if d["spend"] > 0 else 0
                cpc = d["spend"] / d["clicks"] if d["clicks"] > 0 else 0
                days = d["days"]
                print(f"  {week:<20} ${d['spend']:>6.0f}  ${d['conv_val']:>8.0f}  {roas:>6.1f}x  {d['conv']:>5.1f}  ${cpc:>4.2f}")

    # Also show trend direction
    print("\n" + "=" * 110)
    print("TREND SUMMARY (W1 vs W2 ROAS change)")
    print("=" * 110)
    print(f"{'Campaign':<45} {'W2 ROAS':>10} {'W1 ROAS':>10} {'Change':>10} {'Verdict':<15}")
    print("-" * 110)

    for name, weeks in sorted_campaigns:
        w2_roas = 0
        w1_roas = 0
        if "W2 (8-14天前)" in weeks:
            d = weeks["W2 (8-14天前)"]
            w2_roas = d["conv_val"] / d["spend"] if d["spend"] > 0 else 0
        if "W1 (最近7天)" in weeks:
            d = weeks["W1 (最近7天)"]
            w1_roas = d["conv_val"] / d["spend"] if d["spend"] > 0 else 0

        if w2_roas > 0:
            change = (w1_roas - w2_roas) / w2_roas * 100
            if change > 20:
                verdict = "📈 上升"
            elif change < -20:
                verdict = "📉 下降"
            else:
                verdict = "➡️ 稳定"
            print(f"{name:<45} {w2_roas:>8.1f}x  {w1_roas:>8.1f}x  {change:>+8.0f}%  {verdict}")
        else:
            print(f"{name:<45} {'N/A':>10}  {w1_roas:>8.1f}x  {'N/A':>10}  新Campaign")

if __name__ == "__main__":
    main()

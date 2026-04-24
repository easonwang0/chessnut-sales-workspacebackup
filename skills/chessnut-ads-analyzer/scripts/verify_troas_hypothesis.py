import yaml
from google.ads.googleads.client import GoogleAdsClient
from collections import defaultdict

def main():
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"

    # Get daily budget + 7-day spend
    query = """
        SELECT
            campaign.name,
            campaign.campaign_budget,
            campaign_budget.amount_micros,
            campaign_budget.period,
            metrics.cost_micros,
            metrics.conversions_value,
            metrics.conversions,
            metrics.clicks,
            segments.date
        FROM campaign
        WHERE segments.date BETWEEN '2026-04-17' AND '2026-04-23'
        AND metrics.cost_micros > 0
        AND campaign.status != 'REMOVED'
        ORDER BY campaign.name, segments.date
    """

    request = googleads_client.get_type("SearchGoogleAdsRequest")
    request.customer_id = customer_id
    request.query = query

    response = ga_service.search(request)

    campaign_data = defaultdict(lambda: {
        "daily_budget": 0,
        "budget_period": "",
        "total_spend": 0,
        "total_conv_val": 0,
        "total_conv": 0,
        "total_clicks": 0,
        "days": 0
    })

    for row in response:
        name = row.campaign.name
        budget_micros = row.campaign_budget.amount_micros if row.campaign_budget else 0
        period = row.campaign_budget.period.name if row.campaign_budget else "UNKNOWN"
        daily_budget = budget_micros / 1_000_000

        d = campaign_data[name]
        d["daily_budget"] = daily_budget
        d["budget_period"] = period
        d["total_spend"] += row.metrics.cost_micros / 1_000_000
        d["total_conv_val"] += row.metrics.conversions_value
        d["total_conv"] += row.metrics.conversions
        d["total_clicks"] += row.metrics.clicks
        d["days"] += 1

    # Analyze
    print("=" * 120)
    print("预算使用率分析 — 验证「tROAS超标→系统不花预算」假说")
    print("=" * 120)
    print(f"{'Campaign':<42} {'日预算':>7} {'7天预算':>9} {'7天花费':>9} {'使用率':>7} {'ROAS':>7} {'判断'}")
    print("-" * 120)

    # Sort by ROAS desc
    sorted_campaigns = sorted(
        campaign_data.items(),
        key=lambda x: x[1]["total_conv_val"] / x[1]["total_spend"] if x[1]["total_spend"] > 0 else 0,
        reverse=True
    )

    under_spend_high_roas = []

    for name, d in sorted_campaigns:
        roas = d["total_conv_val"] / d["total_spend"] if d["total_spend"] > 0 else 0
        budget_7d = d["daily_budget"] * 7
        usage = d["total_spend"] / budget_7d * 100 if budget_7d > 0 else 0

        if usage < 80 and roas > 6:
            verdict = "🟡 花不完+高ROAS"
            under_spend_high_roas.append((name, d, roas, usage))
        elif usage < 80 and roas < 4:
            verdict = "🔴 花不完+低ROAS"
        elif usage >= 95:
            verdict = "✅ 花满了"
        else:
            verdict = "➡️ 正常"

        print(f"{name:<42} ${d['daily_budget']:>5.0f}  ${budget_7d:>7.0f}  ${d['total_spend']:>7.0f}  {usage:>5.0f}%  {roas:>5.1f}x  {verdict}")

    # Summary
    print("\n" + "=" * 120)
    print("结论")
    print("=" * 120)

    if under_spend_high_roas:
        print(f"\n🟡 以下 Campaign ROAS 高但花不完预算（使用率<80%）：")
        print(f"   这些 Campaign 的 tROAS 目标大概率已经被超过，系统在自动减速\n")
        for name, d, roas, usage in under_spend_high_roas:
            budget_7d = d["daily_budget"] * 7
            unspent = budget_7d - d["total_spend"]
            print(f"   {name}")
            print(f"     ROAS: {roas:.1f}x | 预算使用率: {usage:.0f}% | 7天少花了: ${unspent:.0f}")
    else:
        print("\n没有发现「花不完预算+高ROAS」的 Campaign")

    # Also show: campaigns that ARE spending full budget
    full_spend = [(n, d) for n, d in sorted_campaigns if d["total_spend"] / (d["daily_budget"] * 7) >= 0.95]
    if full_spend:
        print(f"\n✅ 以下 Campaign 花满了预算（说明系统认为还需要量）：")
        for name, d in full_spend:
            roas = d["total_conv_val"] / d["total_spend"] if d["total_spend"] > 0 else 0
            print(f"   {name} — ROAS: {roas:.1f}x, 花费: ${d['total_spend']:.0f}/${d['daily_budget']*7:.0f}")

if __name__ == "__main__":
    main()

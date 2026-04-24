import yaml
from google.ads.googleads.client import GoogleAdsClient
from collections import defaultdict

def main():
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"

    # Get Go-related search terms that didn't convert or had low ROAS
    query = """
        SELECT
            search_term_view.search_term,
            campaign.name,
            metrics.clicks,
            metrics.impressions,
            metrics.cost_micros,
            metrics.conversions,
            metrics.conversions_value
        FROM search_term_view
        WHERE segments.date BETWEEN '2026-03-25' AND '2026-04-23'
        AND metrics.cost_micros > 0
        AND campaign.name LIKE '%Go%'
        ORDER BY metrics.cost_micros DESC
    """

    request = googleads_client.get_type("SearchGoogleAdsRequest")
    request.customer_id = customer_id
    request.query = query
    response = ga_service.search(request)

    # Separate: converting vs non-converting
    converting = []
    non_converting = []
    low_roas = []

    for row in response:
        term = row.search_term_view.search_term
        clicks = row.metrics.clicks
        spend = row.metrics.cost_micros / 1_000_000
        conv = row.metrics.conversions
        conv_val = row.metrics.conversions_value
        roas = conv_val / spend if spend > 0 else 0
        campaign = row.campaign.name

        item = {"term": term, "clicks": clicks, "spend": spend, "conv": conv, "roas": roas, "campaign": campaign}

        if conv == 0:
            non_converting.append(item)
        elif roas < 3:
            low_roas.append(item)
        else:
            converting.append(item)

    print("=" * 100)
    print("🔍 Go Campaign 搜索词分析 — 否定关键词参考")
    print("=" * 100)

    print(f"\n🔴 零转化搜索词（建议否定）— 共 {len(non_converting)} 个，展示前 30 个")
    print(f"{'Search Term':<45} {'Clicks':>7} {'Spend':>8} {'Campaign'}")
    print("-" * 100)
    for item in non_converting[:30]:
        print(f"{item['term']:<45} {item['clicks']:>5}  ${item['spend']:>6.0f}  {item['campaign']}")

    print(f"\n🟡 低 ROAS 搜索词（ROAS<3，关注）— 共 {len(low_roas)} 个")
    print(f"{'Search Term':<45} {'Clicks':>7} {'Spend':>8} {'ROAS':>7} {'Campaign'}")
    print("-" * 100)
    for item in low_roas[:20]:
        print(f"{item['term']:<45} {item['clicks']:>5}  ${item['spend']:>6.0f}  {item['roas']:>5.1f}x  {item['campaign']}")

    print(f"\n🟢 高转化搜索词（保留）— 共 {len(converting)} 个")
    print(f"{'Search Term':<45} {'Clicks':>7} {'Spend':>8} {'ROAS':>7} {'Conv':>6}")
    print("-" * 100)
    for item in converting[:15]:
        print(f"{item['term']:<45} {item['clicks']:>5}  ${item['spend']:>6.0f}  {item['roas']:>5.1f}x  {item['conv']:>5.1f}")

    # Also get all converting terms across ALL campaigns to find generic waste
    print("\n\n" + "=" * 100)
    print("🔍 全账户零转化高花费搜索词（通用否定词参考）")
    print("=" * 100)

    query2 = """
        SELECT
            search_term_view.search_term,
            metrics.clicks,
            metrics.cost_micros,
            metrics.conversions
        FROM search_term_view
        WHERE segments.date BETWEEN '2026-03-25' AND '2026-04-23'
        AND metrics.cost_micros > 50
        AND metrics.conversions = 0
        ORDER BY metrics.cost_micros DESC
        LIMIT 30
    """

    request2 = googleads_client.get_type("SearchGoogleAdsRequest")
    request2.customer_id = customer_id
    request2.query = query2
    response2 = ga_service.search(request2)

    print(f"{'Search Term':<50} {'Clicks':>7} {'Spend':>8}")
    print("-" * 70)
    for row in response2:
        term = row.search_term_view.search_term
        clicks = row.metrics.clicks
        spend = row.metrics.cost_micros / 1_000_000
        print(f"{term:<50} {clicks:>5}  ${spend:>6.0f}")

if __name__ == "__main__":
    main()

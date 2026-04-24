import yaml
from google.ads.googleads.client import GoogleAdsClient
from collections import defaultdict

def main():
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"

    go_terms = ["chessnut go", "chestnut go", "chess nut go", "chesnut go", "gochess", "go chess"]

    print("=" * 100)
    print("🔍 Go 相关搜索词 — 迁移前(4/15-4/21) vs 迁移后(4/22-4/24)")
    print("=" * 100)

    for period_start, period_end, label in [
        ("2026-04-15", "2026-04-21", "迁移前 7天"),
        ("2026-04-22", "2026-04-24", "迁移后 3天")
    ]:
        campaign_data = defaultdict(lambda: {"spend": 0, "conv": 0, "conv_val": 0, "clicks": 0, "terms": set()})

        for term in go_terms:
            query = f"""
                SELECT
                    campaign.name,
                    search_term_view.search_term,
                    metrics.clicks,
                    metrics.cost_micros,
                    metrics.conversions,
                    metrics.conversions_value
                FROM search_term_view
                WHERE segments.date BETWEEN '{period_start}' AND '{period_end}'
                AND search_term_view.search_term LIKE '%{term}%'
                AND metrics.cost_micros > 0
            """
            try:
                request = googleads_client.get_type("SearchGoogleAdsRequest")
                request.customer_id = customer_id
                request.query = query
                response = ga_service.search(request)

                for row in response:
                    name = row.campaign.name
                    spend = row.metrics.cost_micros / 1_000_000
                    conv = row.metrics.conversions
                    conv_val = row.metrics.conversions_value
                    clicks = row.metrics.clicks
                    sterm = row.search_term_view.search_term

                    d = campaign_data[name]
                    d["spend"] += spend
                    d["conv"] += conv
                    d["conv_val"] += conv_val
                    d["clicks"] += clicks
                    d["terms"].add(sterm)
            except:
                pass

        total_spend = sum(d["spend"] for d in campaign_data.values())
        total_conv = sum(d["conv"] for d in campaign_data.values())
        total_conv_val = sum(d["conv_val"] for d in campaign_data.values())

        print(f"\n📊 {label} ({period_start} ~ {period_end})")
        print(f"  总花费: ${total_spend:.0f} | 总转化: {total_conv:.1f} | 总转化值: ${total_conv_val:.0f}")
        print(f"  {'Campaign':<45} {'Spend':>8} {'Conv':>6} {'ConvVal':>10} {'词数':>5}")
        print("  " + "-" * 80)

        for name, d in sorted(campaign_data.items(), key=lambda x: x[1]["spend"], reverse=True):
            is_go = "Go" in name and "26-4-22" in name
            marker = " ←新Go" if is_go else ""
            print(f"  {name:<45} ${d['spend']:>6.0f}  {d['conv']:>5.1f}  ${d['conv_val']:>8.0f}  {len(d['terms']):>5}{marker}")

    # Leak check
    print("\n\n" + "=" * 100)
    print("🔍 Go 搜索词在非 Go Campaign 中的泄漏")
    print("=" * 100)

    for period_start, period_end, label in [
        ("2026-04-15", "2026-04-21", "迁移前"),
        ("2026-04-22", "2026-04-24", "迁移后")
    ]:
        leak_spend = 0
        leak_conv = 0
        for term in ["chessnut go", "chestnut go", "chess nut go"]:
            query = f"""
                SELECT
                    metrics.cost_micros,
                    metrics.conversions
                FROM search_term_view
                WHERE segments.date BETWEEN '{period_start}' AND '{period_end}'
                AND search_term_view.search_term LIKE '%{term}%'
                AND campaign.name NOT LIKE '%Go%'
                AND metrics.cost_micros > 0
            """
            try:
                request = googleads_client.get_type("SearchGoogleAdsRequest")
                request.customer_id = customer_id
                request.query = query
                response = ga_service.search(request)
                for row in response:
                    leak_spend += row.metrics.cost_micros / 1_000_000
                    leak_conv += row.metrics.conversions
            except:
                pass

        print(f"  {label}: 非Go Campaign中Go词花费 ${leak_spend:.0f}, 转化 {leak_conv:.1f}")

if __name__ == "__main__":
    main()

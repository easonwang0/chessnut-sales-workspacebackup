import yaml
from google.ads.googleads.client import GoogleAdsClient

def main():
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"

    # Check new Go campaign search terms
    query = """
        SELECT
            search_term_view.search_term,
            metrics.clicks,
            metrics.impressions,
            metrics.cost_micros,
            metrics.conversions,
            metrics.conversions_value,
            metrics.average_cpc,
            segments.date
        FROM search_term_view
        WHERE segments.date BETWEEN '2026-04-22' AND '2026-04-24'
        AND campaign.name = 'Sales-Search-26-4-22-Go'
        AND metrics.cost_micros > 0
        ORDER BY metrics.cost_micros DESC
    """

    request = googleads_client.get_type("SearchGoogleAdsRequest")
    request.customer_id = customer_id
    request.query = query
    response = ga_service.search(request)

    print("=" * 100)
    print("🔍 新 Go Campaign (Sales-Search-26-4-22-Go) — 搜索词报告")
    print("=" * 100)
    print(f"{'Date':<12} {'Search Term':<40} {'Clicks':>7} {'Spend':>8} {'Conv':>6} {'ConvVal':>10}")
    print("-" * 100)

    total_spend = 0
    total_conv = 0
    total_conv_val = 0
    total_clicks = 0

    for row in response:
        term = row.search_term_view.search_term
        clicks = row.metrics.clicks
        impressions = row.metrics.impressions
        spend = row.metrics.cost_micros / 1_000_000
        conv = row.metrics.conversions
        conv_val = row.metrics.conversions_value
        date = row.segments.date

        total_spend += spend
        total_conv += conv
        total_conv_val += conv_val
        total_clicks += clicks

        print(f"{date}  {term:<40} {clicks:>5}  ${spend:>6.0f}  {conv:>5.1f}  ${conv_val:>8.0f}")

    print("-" * 100)
    roas = total_conv_val / total_spend if total_spend > 0 else 0
    cpc = total_spend / total_clicks if total_clicks > 0 else 0
    cvr = total_conv / total_clicks * 100 if total_clicks > 0 else 0
    print(f"{'TOTAL':<52} {total_clicks:>5}  ${total_spend:>6.0f}  {total_conv:>5.1f}  ${total_conv_val:>8.0f}")
    print(f"\n  CPC: ${cpc:.2f} | CVR: {cvr:.1f}% | ROAS: {roas:.1f}x")

    # Check what % of Go terms are going to new vs old
    print("\n\n" + "=" * 100)
    print("🔍 Go 词流量分配：新 Go vs 旧 Campaign (4/22-4/24)")
    print("=" * 100)

    for campaign_filter, label in [
        ("= 'Sales-Search-26-4-22-Go'", "新 Go Campaign"),
        ("!= 'Sales-Search-26-4-22-Go'", "旧 Campaign")
    ]:
        total = 0
        for term in ["chessnut go", "chestnut go", "chess nut go"]:
            query2 = f"""
                SELECT
                    metrics.cost_micros,
                    metrics.conversions,
                    metrics.clicks
                FROM search_term_view
                WHERE segments.date BETWEEN '2026-04-22' AND '2026-04-24'
                AND search_term_view.search_term LIKE '%{term}%'
                AND campaign.name {campaign_filter}
                AND metrics.cost_micros > 0
            """
            try:
                request2 = googleads_client.get_type("SearchGoogleAdsRequest")
                request2.customer_id = customer_id
                request2.query = query2
                response2 = ga_service.search(request2)
                for row in response2:
                    total += row.metrics.cost_micros / 1_000_000
            except:
                pass
        print(f"  {label}: ${total:.0f}")

if __name__ == "__main__":
    main()

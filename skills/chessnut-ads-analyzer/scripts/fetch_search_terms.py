import yaml
from google.ads.googleads.client import GoogleAdsClient
from collections import defaultdict

def main():
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"

    target_campaigns = [
        "Sales-Search-11.13",
        "Sales-Search-25.11.16",
        "Sales-Search-26-1-20YR",
    ]

    for campaign_name in target_campaigns:
        query = f"""
            SELECT
                search_term_view.search_term,
                metrics.clicks,
                metrics.impressions,
                metrics.cost_micros,
                metrics.conversions,
                metrics.conversions_value,
                segments.date
            FROM search_term_view
            WHERE segments.date BETWEEN '2026-04-17' AND '2026-04-23'
            AND campaign.name = '{campaign_name}'
            AND metrics.cost_micros > 0
            ORDER BY metrics.cost_micros DESC
            LIMIT 10
        """

        try:
            request = googleads_client.get_type("SearchGoogleAdsRequest")
            request.customer_id = customer_id
            request.query = query
            response = ga_service.search(request)

            print(f"\n{'='*90}")
            print(f"🔍 {campaign_name} — Top 10 搜索词 (后7天)")
            print(f"{'='*90}")
            print(f"{'Search Term':<40} {'Clicks':>7} {'Spend':>8} {'Conv':>6} {'ROAS':>7}")
            print("-"*90)

            for row in response:
                term = row.search_term_view.search_term
                clicks = row.metrics.clicks
                spend = row.metrics.cost_micros / 1_000_000
                conv = row.metrics.conversions
                conv_val = row.metrics.conversions_value
                roas = conv_val / spend if spend > 0 else 0

                print(f"{term:<40} {clicks:>5}  ${spend:>6.0f}  {conv:>5.1f}  {roas:>5.1f}x")

        except Exception as e:
            print(f"  ⚠️ Error: {e}")

    # Also get first 14 days for comparison
    print("\n\n" + "="*90)
    print("对比：前14天 vs 后7天 搜索词变化")
    print("="*90)

    for campaign_name in target_campaigns:
        for period, start, end in [("前14天", "2026-04-03", "2026-04-16"), ("后7天", "2026-04-17", "2026-04-23")]:
            query = f"""
                SELECT
                    search_term_view.search_term,
                    metrics.clicks,
                    metrics.cost_micros,
                    metrics.conversions
                FROM search_term_view
                WHERE segments.date BETWEEN '{start}' AND '{end}'
                AND campaign.name = '{campaign_name}'
                AND metrics.cost_micros > 0
                ORDER BY metrics.cost_micros DESC
                LIMIT 5
            """
            try:
                request = googleads_client.get_type("SearchGoogleAdsRequest")
                request.customer_id = customer_id
                request.query = query
                response = ga_service.search(request)

                total_spend = 0
                total_conv = 0
                total_clicks = 0
                terms = []
                for row in response:
                    total_spend += row.metrics.cost_micros / 1_000_000
                    total_conv += row.metrics.conversions
                    total_clicks += row.metrics.clicks
                    terms.append(row.search_term_view.search_term)

                avg_cpc = total_spend / total_clicks if total_clicks > 0 else 0
                cvr = total_conv / total_clicks * 100 if total_clicks > 0 else 0
                print(f"\n{campaign_name} [{period}]: Top5词 CPC=${avg_cpc:.2f} CVR={cvr:.1f}% Conv={total_conv:.1f}")
                print(f"  关键词: {', '.join(terms[:3])}")

            except:
                pass

if __name__ == "__main__":
    main()

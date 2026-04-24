import yaml
from google.ads.googleads.client import GoogleAdsClient

def main():
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"

    keywords = [
        "chess.com", "lichess", "chess online", "play chess", "online chess",
        "chess game", "chess app", "learn chess", "chess practice",
        "chess for beginners", "chess training"
    ]

    print("=" * 100)
    print("🔍 象棋平台/在线下棋相关搜索词")
    print("=" * 100)
    print(f"{'Search Term':<45} {'Clicks':>7} {'Spend':>8} {'Conv':>6} {'ConvVal':>10} {'ROAS':>7}")
    print("-" * 100)

    total_spend = 0
    total_conv = 0
    total_conv_val = 0

    for kw in keywords:
        query = f"""
            SELECT
                search_term_view.search_term,
                metrics.clicks,
                metrics.cost_micros,
                metrics.conversions,
                metrics.conversions_value
            FROM search_term_view
            WHERE segments.date BETWEEN '2026-03-25' AND '2026-04-23'
            AND search_term_view.search_term LIKE '%{kw}%'
            AND metrics.cost_micros > 0
            ORDER BY metrics.conversions_value DESC
            LIMIT 5
        """

        try:
            request = googleads_client.get_type("SearchGoogleAdsRequest")
            request.customer_id = customer_id
            request.query = query
            response = ga_service.search(request)

            for row in response:
                term = row.search_term_view.search_term
                clicks = row.metrics.clicks
                spend = row.metrics.cost_micros / 1_000_000
                conv = row.metrics.conversions
                conv_val = row.metrics.conversions_value
                roas = conv_val / spend if spend > 0 else 0

                total_spend += spend
                total_conv += conv
                total_conv_val += conv_val

                print(f"{term:<45} {clicks:>5}  ${spend:>6.0f}  {conv:>5.1f}  ${conv_val:>8.0f}  {roas:>5.1f}x")
        except:
            pass

    print("-" * 100)
    total_roas = total_conv_val / total_spend if total_spend > 0 else 0
    print(f"{'TOTAL':<45} {'':>5}  ${total_spend:>6.0f}  {total_conv:>5.1f}  ${total_conv_val:>8.0f}  {total_roas:>5.1f}x")

if __name__ == "__main__":
    main()

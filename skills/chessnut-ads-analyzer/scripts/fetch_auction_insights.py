import yaml
from google.ads.googleads.client import GoogleAdsClient
from collections import defaultdict

def main():
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"

    # Auction Insights for crashed campaigns - to see competitor activity
    target_campaigns = [
        "Sales-Search-11.13",
        "Sales-Search-2.15",
        "Sales-Search-25.11.16",
        "Sales-Search-26-1-20YR",
        "Sales-Search-AR-11-19-竞品关键词"
    ]

    for campaign_name in target_campaigns:
        query = f"""
            SELECT
                campaign.name,
                segments.date,
                auction_insights.domain,
                auction_insights.impression_share,
                auction_insights.overlap_rate,
                auction_insights.outranking_share,
                auction_insights.average_position
            FROM auction_insights_report
            WHERE segments.date BETWEEN '2026-04-03' AND '2026-04-23'
            AND campaign.name = '{campaign_name}'
            ORDER BY segments.date, auction_insights.impression_share DESC
        """

        try:
            request = googleads_client.get_type("SearchGoogleAdsRequest")
            request.customer_id = customer_id
            request.query = query

            response = ga_service.search(request)

            # Aggregate by domain: first 14 days vs last 7 days
            domain_data = defaultdict(lambda: {"early": [], "late": []})

            for row in response:
                from datetime import date as dt_date
                row_date = row.segments.date
                if hasattr(row_date, 'year'):
                    row_dt = dt_date(row_date.year, row_date.month, row_date.day)
                else:
                    parts = str(row_date).split('-')
                    row_dt = dt_date(int(parts[0]), int(parts[1]), int(parts[2]))

                domain = row.auction_insights.domain
                imp_share = row.auction_insights.impression_share
                overlap = row.auction_insights.overlap_rate

                period = "early" if row_dt < dt_date(2026, 4, 17) else "late"
                domain_data[domain][period].append({
                    "imp_share": imp_share,
                    "overlap": overlap
                })

            print(f"\n{'='*90}")
            print(f"🔍 {campaign_name} — Auction Insights (竞品曝光对比)")
            print(f"{'='*90}")
            print(f"{'Domain':<35} {'前14天曝光份额':>15} {'后7天曝光份额':>15} {'变化':>10}")
            print("-"*90)

            for domain, periods in sorted(domain_data.items(), key=lambda x: sum(d["imp_share"] for d in x[1].get("late", []))/max(len(x[1].get("late",[])),1), reverse=True):
                early_avg = sum(d["imp_share"] for d in periods["early"]) / len(periods["early"]) if periods["early"] else 0
                late_avg = sum(d["imp_share"] for d in periods["late"]) / len(periods["late"]) if periods["late"] else 0
                change = (late_avg - early_avg) / early_avg * 100 if early_avg > 0 else 0

                if late_avg > early_avg * 1.2:
                    flag = "📈"
                elif late_avg < early_avg * 0.8:
                    flag = "📉"
                else:
                    flag = "➡️"

                print(f"{domain:<35} {early_avg:>13.1%}  {late_avg:>13.1%}  {change:>+8.0f}% {flag}")

        except Exception as e:
            print(f"\n⚠️ {campaign_name}: {e}")

if __name__ == "__main__":
    main()

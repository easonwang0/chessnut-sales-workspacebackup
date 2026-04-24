import yaml
from google.ads.googleads.client import GoogleAdsClient

def main():
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"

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
                ad_group.name,
                ad_group_ad.ad.id,
                ad_group_ad.ad.final_urls,
                metrics.clicks,
                metrics.conversions,
                metrics.cost_micros
            FROM ad_group_ad
            WHERE campaign.name = '{campaign_name}'
            AND ad_group_ad.status != 'REMOVED'
            AND metrics.cost_micros > 0
            AND segments.date BETWEEN '2026-04-17' AND '2026-04-23'
            ORDER BY metrics.cost_micros DESC
            LIMIT 5
        """

        try:
            request = googleads_client.get_type("SearchGoogleAdsRequest")
            request.customer_id = customer_id
            request.query = query
            response = ga_service.search(request)

            print(f"\n{'='*80}")
            print(f"🔍 {campaign_name}")
            print(f"{'='*80}")

            seen = set()
            for row in response:
                urls = row.ad_group_ad.ad.final_urls
                ad_id = row.ad_group_ad.ad.id
                spend = row.metrics.cost_micros / 1_000_000
                conv = row.metrics.conversions
                clicks = row.metrics.clicks
                key = (ad_id, tuple(urls))
                if key not in seen:
                    seen.add(key)
                    for url in urls:
                        print(f"  Ad ID: {ad_id} | AG: {row.ad_group.name}")
                        print(f"  URL: {url}")
                        print(f"  Spend: ${spend:.0f} | Clicks: {clicks} | Conv: {conv:.1f}")
                        print()
        except Exception as e:
            print(f"  ⚠️ Error: {e}")

if __name__ == "__main__":
    main()

import yaml
from google.ads.googleads.client import GoogleAdsClient
from collections import defaultdict

def main():
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"

    # Focus on the 5 crashed campaigns - daily data for last 21 days
    target_campaigns = [
        "Sales-Search-11.13",
        "Sales-Search-2.15",
        "Sales-Search-25.11.16",
        "Sales-Search-26-1-20YR",
        "Sales-Search-AR-11-19-竞品关键词"
    ]

    query = """
        SELECT
            campaign.name,
            segments.date,
            metrics.clicks,
            metrics.impressions,
            metrics.cost_micros,
            metrics.conversions,
            metrics.conversions_value,
            metrics.average_cpc,
            metrics.search_impression_share,
            metrics.average_page_views,
            metrics.bounce_rate
        FROM campaign
        WHERE segments.date BETWEEN '2026-04-03' AND '2026-04-23'
        AND metrics.cost_micros > 0
        AND campaign.status != 'REMOVED'
        ORDER BY campaign.name, segments.date
    """

    request = googleads_client.get_type("SearchGoogleAdsRequest")
    request.customer_id = customer_id
    request.query = query

    response = ga_service.search(request)

    campaign_daily = defaultdict(list)

    for row in response:
        name = row.campaign.name
        if name not in target_campaigns:
            continue

        from datetime import date as dt_date
        row_date = row.segments.date
        if hasattr(row_date, 'year'):
            row_dt = dt_date(row_date.year, row_date.month, row_date.day)
        else:
            parts = str(row_date).split('-')
            row_dt = dt_date(int(parts[0]), int(parts[1]), int(parts[2]))

        spend = row.metrics.cost_micros / 1_000_000
        conv_val = row.metrics.conversions_value
        conv = row.metrics.conversions
        clicks = row.metrics.clicks
        impressions = row.metrics.impressions
        cpc = row.metrics.average_cpc / 1_000_000 if row.metrics.average_cpc else 0
        ctr = clicks / impressions * 100 if impressions > 0 else 0
        cvr = conv / clicks * 100 if clicks > 0 else 0
        roas = conv_val / spend if spend > 0 else 0
        bounce = row.metrics.bounce_rate

        campaign_daily[name].append({
            "date": row_dt,
            "spend": spend,
            "conv_val": conv_val,
            "conv": conv,
            "clicks": clicks,
            "impressions": impressions,
            "cpc": cpc,
            "ctr": ctr,
            "cvr": cvr,
            "roas": roas,
            "bounce": bounce
        })

    # Print daily breakdown
    for name in target_campaigns:
        if name not in campaign_daily:
            continue
        data = sorted(campaign_daily[name], key=lambda x: x["date"])

        print(f"\n{'='*100}")
        print(f"📊 {name}")
        print(f"{'='*100}")
        print(f"{'Date':<12} {'Spend':>7} {'Clicks':>7} {'CPC':>6} {'CTR':>6} {'Conv':>5} {'CVR':>6} {'ROAS':>6} {'Bounce':>6}")
        print("-"*100)

        for d in data:
            print(f"{d['date']}  ${d['spend']:>5.0f}  {d['clicks']:>5}  ${d['cpc']:>4.2f}  {d['ctr']:>5.1f}%  {d['conv']:>4.1f}  {d['cvr']:>5.1f}%  {d['roas']:>5.1f}x  {d['bounce']:>5.1f}%")

        # Summary: first 14 days (Apr 3-16) vs last 7 days (Apr 17-23)
        from datetime import date as dt_date
        cutoff = dt_date(2026, 4, 17)
        first_half = [d for d in data if d["date"] < cutoff]
        second_half = [d for d in data if d["date"] >= cutoff]

        if first_half and second_half:
            fh_spend = sum(d["spend"] for d in first_half)
            fh_conv = sum(d["conv"] for d in first_half)
            fh_conv_val = sum(d["conv_val"] for d in first_half)
            fh_clicks = sum(d["clicks"] for d in first_half)
            fh_cpc = fh_spend / fh_clicks if fh_clicks > 0 else 0
            fh_cvr = fh_conv / fh_clicks * 100 if fh_clicks > 0 else 0
            fh_roas = fh_conv_val / fh_spend if fh_spend > 0 else 0

            sh_spend = sum(d["spend"] for d in second_half)
            sh_conv = sum(d["conv"] for d in second_half)
            sh_conv_val = sum(d["conv_val"] for d in second_half)
            sh_clicks = sum(d["clicks"] for d in second_half)
            sh_cpc = sh_spend / sh_clicks if sh_clicks > 0 else 0
            sh_cvr = sh_conv / sh_clicks * 100 if sh_clicks > 0 else 0
            sh_roas = sh_conv_val / sh_spend if sh_spend > 0 else 0

            print(f"\n  前14天 vs 后7天:")
            print(f"  CPC:  ${fh_cpc:.2f} → ${sh_cpc:.2f}  ({(sh_cpc-fh_cpc)/fh_cpc*100:+.0f}%)")
            print(f"  CVR:  {fh_cvr:.1f}% → {sh_cvr:.1f}%  ({(sh_cvr-fh_cvr)/fh_cvr*100:+.0f}%)")
            print(f"  ROAS: {fh_roas:.1f}x → {sh_roas:.1f}x")

            # Diagnose
            if sh_cpc > fh_cpc * 1.3:
                print(f"  ⚠️ CPC 涨了 {(sh_cpc-fh_cpc)/fh_cpc*100:.0f}% — 竞争加剧或质量分下降")
            if sh_cvr < fh_cvr * 0.7:
                print(f"  ⚠️ 转化率跌了 {(1-sh_cvr/fh_cvr)*100:.0f}% — 落地页或流量质量问题")
            if sh_roas < fh_roas * 0.5:
                print(f"  🔴 ROAS 腰斩 — 需要深入排查")

if __name__ == "__main__":
    main()

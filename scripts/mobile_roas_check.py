#!/usr/bin/env python3
"""
谷歌广告每日报表生成器
表格格式 + 日期对比
"""

from google.ads.googleads.client import GoogleAdsClient
from datetime import datetime, timedelta


def get_daily_data(googleads_client, ga_service, customer_id, date_str):
    query = f"""
        SELECT
            segments.device,
            metrics.clicks,
            metrics.impressions,
            metrics.cost_micros,
            metrics.conversions,
            metrics.conversions_value,
            metrics.ctr
        FROM campaign
        WHERE segments.date = '{date_str}'
        AND metrics.cost_micros > 0
        AND campaign.status = 'ENABLED'
    """

    request = googleads_client.get_type("SearchGoogleAdsRequest")
    request.customer_id = customer_id
    request.query = query
    response = ga_service.search(request=request)

    total = {"spend": 0, "clicks": 0, "impr": 0, "conv": 0, "value": 0}
    devices = {}

    for row in response:
        cost = row.metrics.cost_micros / 1000000
        clicks = row.metrics.clicks
        impr = row.metrics.impressions
        conv = row.metrics.conversions
        value = row.metrics.conversions_value
        dev = row.segments.device.name

        total["spend"] += cost
        total["clicks"] += clicks
        total["impr"] += impr
        total["conv"] += conv
        total["value"] += value

        if dev not in devices:
            devices[dev] = {"spend": 0, "conv": 0, "value": 0}
        devices[dev]["spend"] += cost
        devices[dev]["conv"] += conv
        devices[dev]["value"] += value

    total["roas"] = (total["value"] / total["spend"]) if total["spend"] > 0 else 0
    total["ctr"] = (total["clicks"] / total["impr"]) if total["impr"] > 0 else 0

    for dev in devices:
        devices[dev]["roas"] = (devices[dev]["value"] / devices[dev]["spend"]) if devices[dev]["spend"] > 0 else 0

    return total, devices


def change_str(today, yesterday):
    if yesterday == 0:
        return "-"
    change = (today - yesterday) / yesterday * 100
    if change > 0:
        return f"↑{change:.1f}%"
    elif change < 0:
        return f"↓{abs(change):.1f}%"
    return "→0.0%"


def format_report(date_today, date_yest, date_before, t_today, t_yest, t_before, d_today, d_yest, d_before):
    # Short date format MM-DD
    d1 = date_today[5:]
    d2 = date_yest[5:]
    d3 = date_before[5:]

    lines = []
    lines.append(f"📊 谷歌广告每日报告")
    lines.append("━━━━━━━━━━━━━━━━━━━━━━━")
    lines.append("")
    lines.append(f"📅 日期: {d1}")
    lines.append("")

    lines.append(f"💰 花费: ${t_today['spend']:,.2f}")
    lines.append(f"   ({d2}: ${t_yest['spend']:,.2f}) {change_str(t_today['spend'], t_yest['spend'])}")
    lines.append(f"   ({d3}: ${t_before['spend']:,.2f}) {change_str(t_today['spend'], t_before['spend'])}")
    lines.append("")

    lines.append(f"🔁 转化: {t_today['conv']:.1f}")
    lines.append(f"   ({d2}: {t_yest['conv']:.1f}) {change_str(t_today['conv'], t_yest['conv'])}")
    lines.append(f"   ({d3}: {t_before['conv']:.1f}) {change_str(t_today['conv'], t_before['conv'])}")
    lines.append("")

    lines.append(f"👁️ 展示: {t_today['impr']:,}")
    lines.append(f"   ({d2}: {t_yest['impr']:,}) {change_str(t_today['impr'], t_yest['impr'])}")
    lines.append(f"   ({d3}: {t_before['impr']:,}) {change_str(t_today['impr'], t_before['impr'])}")
    lines.append("")

    lines.append(f"🖱️ 点击: {t_today['clicks']:,}")
    lines.append(f"   ({d2}: {t_yest['clicks']:,}) {change_str(t_today['clicks'], t_yest['clicks'])}")
    lines.append(f"   ({d3}: {t_before['clicks']:,}) {change_str(t_today['clicks'], t_before['clicks'])}")
    lines.append("")

    lines.append(f"📈 ROAS: {t_today['roas']:.2f}x")
    lines.append(f"   ({d2}: {t_yest['roas']:.2f}x) {change_str(t_today['roas'], t_yest['roas'])}")
    lines.append(f"   ({d3}: {t_before['roas']:.2f}x) {change_str(t_today['roas'], t_before['roas'])}")
    lines.append("")

    lines.append("📱 设备渠道 ROAS")
    for dev_key, dev_label in [("MOBILE", "Mobile"), ("DESKTOP", "Desktop"), ("TABLET", "Tablet")]:
        t_roas = d_today.get(dev_key, {}).get("roas", 0)
        y_roas = d_yest.get(dev_key, {}).get("roas", 0)
        b_roas = d_before.get(dev_key, {}).get("roas", 0)
        lines.append(f"  {dev_label}: {t_roas:.2f}x")
        lines.append(f"     ({d2}: {y_roas:.2f}x) {change_str(t_roas, y_roas)}")
        lines.append(f"     ({d3}: {b_roas:.2f}x) {change_str(t_roas, b_roas)}")

    return "\n".join(lines)


def main():
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga = client.get_service("GoogleAdsService")
    cid = "2000510629"

    today = datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    day_before = (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d")

    t_today, d_today = get_daily_data(client, ga, cid, today)
    t_yest, d_yest = get_daily_data(client, ga, cid, yesterday)
    t_before, d_before = get_daily_data(client, ga, cid, day_before)

    report = format_report(today, yesterday, day_before, t_today, t_yest, t_before, d_today, d_yest, d_before)
    print(report)


if __name__ == "__main__":
    main()

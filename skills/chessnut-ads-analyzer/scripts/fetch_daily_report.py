import sys
import yaml
from datetime import datetime, timedelta
from google.ads.googleads.client import GoogleAdsClient

DEVICE_MAP = {2: "DESKTOP", 3: "MOBILE", 4: "TABLET", 0: "CONNECTED_TV", 5: "OTHER", 1: "UNSPECIFIED"}

def check_token_valid(yaml_path="/root/.openclaw/workspace/google-ads.yaml"):
    """Pre-flight check: detect expired/revoked OAuth token before running report."""
    try:
        client = GoogleAdsClient.load_from_storage(path=yaml_path)
        ga_service = client.get_service("GoogleAdsService")
        # Minimal query to test auth
        request = client.get_type("SearchGoogleAdsRequest")
        request.customer_id = "2000510629"
        request.query = "SELECT customer.id FROM customer LIMIT 1"
        ga_service.search(request=request)
        return True
    except Exception as e:
        err = str(e)
        if "invalid_grant" in err or "Token has been expired" in err or "UNAUTHENTICATED" in err:
            print("ALERT:GOOGLE_ADS_TOKEN_EXPIRED", file=sys.stderr)
        return False

def fetch_daily_report(target_date):
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    try:
        googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
        ga_service = googleads_client.get_service("GoogleAdsService")
        customer_id = "2000510629"
        
        # Overall metrics
        query = f"""
            SELECT
                metrics.clicks,
                metrics.impressions,
                metrics.cost_micros,
                metrics.conversions,
                metrics.conversions_value,
                metrics.orders
            FROM campaign
            WHERE segments.date = '{target_date}'
            AND metrics.cost_micros > 0
        """
        
        request = googleads_client.get_type("SearchGoogleAdsRequest")
        request.customer_id = customer_id
        request.query = query
        
        total_clicks = total_impressions = 0
        total_cost = total_conv = total_value = total_orders = 0
        
        for row in ga_service.search(request=request):
            total_clicks += row.metrics.clicks
            total_impressions += row.metrics.impressions
            total_cost += row.metrics.cost_micros / 1000000
            total_conv += row.metrics.conversions
            total_value += row.metrics.conversions_value
            total_orders += row.metrics.orders
        
        roas = (total_value / total_cost) if total_cost > 0 else 0
        
        # Device breakdown
        device_query = f"""
            SELECT
                segments.device,
                metrics.cost_micros,
                metrics.conversions_value
            FROM campaign
            WHERE segments.date = '{target_date}'
        """
        
        request2 = googleads_client.get_type("SearchGoogleAdsRequest")
        request2.customer_id = customer_id
        request2.query = device_query
        
        device_data = {}
        for row in ga_service.search(request=request2):
            device_enum = int(row.segments.device)
            device = DEVICE_MAP.get(device_enum, f"UNKNOWN_{device_enum}")
            cost = row.metrics.cost_micros / 1000000
            value = row.metrics.conversions_value
            if device not in device_data:
                device_data[device] = {"cost": 0, "value": 0}
            device_data[device]["cost"] += cost
            device_data[device]["value"] += value
        
        return {
            "date": target_date,
            "cost": total_cost,
            "clicks": total_clicks,
            "impressions": total_impressions,
            "orders": total_orders,
            "conversions": total_conv,
            "conv_value": total_value,
            "roas": roas,
            "devices": device_data
        }
        
    except Exception as e:
        print(f"Failed: {e}", file=sys.stderr)
        return None

def fmt_pct(current, previous):
    if previous == 0:
        return "-"
    change = ((current - previous) / previous) * 100
    if change > 0: return f"↑{change:.1f}%"
    if change < 0: return f"↓{abs(change):.1f}%"
    return "-"

def dev_roas(d):
    return f"{d['value']/d['cost']:.2f}x" if d["cost"] > 0 else "0.00x"

def print_report(data, prev1, prev2, prev3, label, p1_date, p2_date, p3_date, suffix=""):
    if not data:
        return
    print(f"📊 谷歌广告每日报告")
    print(f"━━━━━━━━━━━━━━━━━━━━━━")
    print(f"📅 日期: {label}{suffix}")
    print(f"💰 花费: ${data['cost']:.2f}")
    if prev1: print(f"({p1_date}: ${prev1['cost']:.2f}) {fmt_pct(data['cost'], prev1['cost'])}")
    if prev2: print(f"({p2_date}: ${prev2['cost']:.2f}) {fmt_pct(data['cost'], prev2['cost'])}")
    if prev3: print(f"({p3_date}: ${prev3['cost']:.2f}) {fmt_pct(data['cost'], prev3['cost'])}")
    print(f"🛒 购买: {data['orders']:.1f}")
    if prev1: print(f"({p1_date}: {prev1['orders']:.1f}) {fmt_pct(data['orders'], prev1['orders'])}")
    if prev2: print(f"({p2_date}: {prev2['orders']:.1f}) {fmt_pct(data['orders'], prev2['orders'])}")
    if prev3: print(f"({p3_date}: {prev3['orders']:.1f}) {fmt_pct(data['orders'], prev3['orders'])}")
    print(f"🔁 转化: {data['conversions']:.1f}")
    if prev1: print(f"({p1_date}: {prev1['conversions']:.1f}) {fmt_pct(data['conversions'], prev1['conversions'])}")
    if prev2: print(f"({p2_date}: {prev2['conversions']:.1f}) {fmt_pct(data['conversions'], prev2['conversions'])}")
    if prev3: print(f"({p3_date}: {prev3['conversions']:.1f}) {fmt_pct(data['conversions'], prev3['conversions'])}")
    print(f"💵 转化价值: ${data['conv_value']:.2f}")
    if prev1: print(f"({p1_date}: ${prev1['conv_value']:.2f}) {fmt_pct(data['conv_value'], prev1['conv_value'])}")
    if prev2: print(f"({p2_date}: ${prev2['conv_value']:.2f}) {fmt_pct(data['conv_value'], prev2['conv_value'])}")
    if prev3: print(f"({p3_date}: ${prev3['conv_value']:.2f}) {fmt_pct(data['conv_value'], prev3['conv_value'])}")
    print(f"👁️ 展示: {data['impressions']:,}")
    if prev1: print(f"({p1_date}: {prev1['impressions']:,}) {fmt_pct(data['impressions'], prev1['impressions'])}")
    if prev2: print(f"({p2_date}: {prev2['impressions']:,}) {fmt_pct(data['impressions'], prev2['impressions'])}")
    if prev3: print(f"({p3_date}: {prev3['impressions']:,}) {fmt_pct(data['impressions'], prev3['impressions'])}")
    print(f"🖱️ 点击: {data['clicks']:,}")
    if prev1: print(f"({p1_date}: {prev1['clicks']:,}) {fmt_pct(data['clicks'], prev1['clicks'])}")
    if prev2: print(f"({p2_date}: {prev2['clicks']:,}) {fmt_pct(data['clicks'], prev2['clicks'])}")
    if prev3: print(f"({p3_date}: {prev3['clicks']:,}) {fmt_pct(data['clicks'], prev3['clicks'])}")
    print(f"📈 ROAS: {data['roas']:.2f}x")
    if prev1: print(f"({p1_date}: {prev1['roas']:.2f}x) {fmt_pct(data['roas'], prev1['roas'])}")
    if prev2: print(f"({p2_date}: {prev2['roas']:.2f}x) {fmt_pct(data['roas'], prev2['roas'])}")
    if prev3: print(f"({p3_date}: {prev3['roas']:.2f}x) {fmt_pct(data['roas'], prev3['roas'])}")
    print("📱 设备渠道 ROAS")
    for key in ["MOBILE", "DESKTOP", "TABLET"]:
        label_name = key.title()
        cur_roas = 0
        if key in data["devices"]:
            d = data["devices"][key]
            cur_roas = d["value"]/d["cost"] if d["cost"]>0 else 0
        print(f"{label_name}: {cur_roas:.2f}x")
        for prev, pdate in [(prev1, p1_date), (prev2, p2_date), (prev3, p3_date)]:
            if prev and key in prev["devices"]:
                p = prev["devices"][key]
                prv = p["value"]/p["cost"] if p["cost"]>0 else 0
                print(f"({pdate}: {prv:.2f}x) {fmt_pct(cur_roas, prv)}")
            elif prev:
                print(f"({pdate}: 0.00x) -")

if __name__ == "__main__":
    # Pre-flight token check
    if not check_token_valid():
        print("❌ Google Ads Token 已过期或被撤销，需要重新授权。请找栗子处理。")
        sys.exit(1)

    today = datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    day_before = (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d")
    day_before2 = (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d")

    d0 = fetch_daily_report(today)
    d1 = fetch_daily_report(yesterday)
    d2 = fetch_daily_report(day_before)
    d3 = fetch_daily_report(day_before2)

    t_date = datetime.now().strftime("%m-%d")
    y_date = (datetime.now() - timedelta(days=1)).strftime("%m-%d")
    b_date = (datetime.now() - timedelta(days=2)).strftime("%m-%d")
    b2_date = (datetime.now() - timedelta(days=3)).strftime("%m-%d")

    print_report(d0, d1, d2, d3, t_date, y_date, b_date, b2_date)

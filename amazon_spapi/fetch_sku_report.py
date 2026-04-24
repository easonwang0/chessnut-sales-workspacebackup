#!/usr/bin/env python3
"""
用 Reports API 拉取含 SKU 明细的订单报告，生成备货用 Excel
报告类型: GET_FLAT_FILE_ALL_ORDERS_DATA_BY_ORDER_DATE_GENERAL (含 SKU/ASIN/数量)
"""
import requests, csv, json, os, time, io, openpyxl
from collections import defaultdict
from datetime import datetime

CLIENT_ID = "REDACTED_AMAZON_CLIENT_ID"
CLIENT_SECRET = "REDACTED_AMAZON_CLIENT_SECRET"
REFRESH_TOKENS = {
    "na": "REDACTED_AMAZON_REFRESH_TOKEN-1IQun_dIsDlGb3wkFcgjhm1fpuoS_dawT3oBHC420F6EvMgipejt6N7O06ZHl5xtHlyXlIbpTnDZuPkZwaEo8XqopJPtlHmLT_U0ENSbrmAHfIiQpCnrLSPEtNafFQCyR1NQNWNpvuPTG6xeRbSL7u06eDDmwGDt16bUbuYo-zOAJA05HhGgBRwXxx892zlY34lN-WQRpBaQFAlNc5oxwJxYiTFUN-KeoN3mp9h0ef6J9hZakHRUANa3LoxXR-6hfQgF1tKq8kcrhMgzEx2TzpPmaugXU6KVtn11DHUGJPGbEwmVPiav1UKHXKNW7ny7rqlKmF4oc6n2",
    "eu": "REDACTED_AMAZON_REFRESH_TOKEN-YVE_fLerQZrqEcu2YKtcbIvRFypI2M0mE_XDik52rxha6IeUSKIMqbX1eB6EItlHN8gQJ-WK1MmFaLYfO_814S6V3eIncfzGebpcdbMgoejwzGEOkZ1U1C55yNgJzecRXi2yYNVfvTnhJPBi_IPTfp6AaphoWQPzryip1Dj_duPSj3rEQhwGe3NDdo9TBQofyVezor01IgL9v_toIJra876ZvN8A39b_sP0l9TzK0jujHd6IPV2AeRxOq3dEQ2Ml1vtG-bgZm_WSCvKMYN5Lc",
}
ENDPOINTS = {"na": "https://sellingpartnerapi-na.amazon.com", "eu": "https://sellingpartnerapi-eu.amazon.com"}
MARKETPLACES = {
    "US": {"region": "na", "id": "ATVPDKIKX0DER"},
    "CA": {"region": "na", "id": "A2EUQ1WTGCTBG2"},
    "MX": {"region": "na", "id": "A1AM78C64UM0Y8"},
    "UK": {"region": "eu", "id": "A1F83G8C2ARO7P"},
    "DE": {"region": "eu", "id": "A1PA6795UKMFR9"},
    "FR": {"region": "eu", "id": "A13V1IB3VIYZZH"},
    "IT": {"region": "eu", "id": "APJ6JRA9NG5V4"},
    "ES": {"region": "eu", "id": "A1RKKUPIHCS9HS"},
    "NL": {"region": "eu", "id": "A1805IZSGTT6HS"},
    "BE": {"region": "eu", "id": "AMEN7PMS3EDWL"},
}
DATA_DIR = "./sales_data"

tokens = {}
def get_token(region):
    if region in tokens and tokens[region]["exp"] > time.time() + 60:
        return tokens[region]["tok"]
    resp = requests.post("https://api.amazon.com/auth/o2/token", data={
        "grant_type": "refresh_token", "refresh_token": REFRESH_TOKENS[region],
        "client_id": CLIENT_ID, "client_secret": CLIENT_SECRET,
    }, timeout=30)
    resp.raise_for_status()
    d = resp.json()
    tokens[region] = {"tok": d["access_token"], "exp": time.time() + d.get("expires_in", 3600)}
    print(f"  [Token] {region.upper()} refreshed")
    return tokens[region]["tok"]

def sp_api(method, path, region, mp_id, params=None, json_body=None):
    token = get_token(region)
    url = f"{ENDPOINTS[region]}{path}"
    headers = {"x-amz-access-token": token, "Accept": "application/json"}
    if params is None: params = {}
    resp = requests.request(method, url, headers=headers, params=params, json=json_body)
    if resp.status_code == 429:
        wait = int(resp.headers.get("Retry-After", 30))
        print(f"    [RateLimit] wait {wait}s")
        time.sleep(wait)
        return sp_api(method, path, region, mp_id, params, json_body)
    resp.raise_for_status()
    return resp.json()

def pull_report_for_region(region, mp_ids, start, end):
    """为一个 region 拉取报告（包含所有该 region 的 marketplace）"""
    report_type = "GET_FLAT_FILE_ALL_ORDERS_DATA_BY_ORDER_DATE_GENERAL"
    print(f"\n[{region.upper()}] 请求报告 {start} → {end}")
    
    body = {
        "reportType": report_type,
        "marketplaceIds": mp_ids,
        "dataStartTime": f"{start}T00:00:00Z",
        "dataEndTime": f"{end}T23:59:59Z",
    }
    data = sp_api("POST", "/reports/2021-06-30/reports", region, mp_ids[0], json_body=body)
    report_id = data.get("reportId")
    print(f"  Report ID: {report_id}")
    
    # 等待完成
    for i in range(60):
        data = sp_api("GET", f"/reports/2021-06-30/reports/{report_id}", region, mp_ids[0])
        status = data.get("processingStatus")
        if status == "DONE":
            doc_id = data.get("reportDocumentId")
            print(f"  状态: DONE, Document ID: {doc_id}")
            break
        elif status in ("FATAL", "CANCELLED"):
            print(f"  状态: {status} - 失败")
            return None
        print(f"  状态: {status}, 等待中...")
        time.sleep(15)
    else:
        print(f"  超时!")
        return None
    
    # 下载
    token = get_token(region)
    url = f"{ENDPOINTS[region]}/reports/2021-06-30/documents/{doc_id}"
    resp = requests.get(url, headers={"x-amz-access-token": token})
    resp.raise_for_status()
    doc_info = resp.json()
    report_url = doc_info.get("url")
    
    report_resp = requests.get(report_url)
    report_resp.raise_for_status()
    return report_resp.text

def parse_amount(s):
    """Parse currency string like '$779.74' or '779.74' to float"""
    try:
        return float(str(s).replace("$", "").replace(",", "").replace("€", "").replace("£", "").strip())
    except:
        return 0.0

def date_segments(start, end, days=28):
    """将日期范围分成不超过 days 天的段"""
    from datetime import timedelta
    s = datetime.strptime(start, "%Y-%m-%d")
    e = datetime.strptime(end, "%Y-%m-%d")
    segments = []
    while s < e:
        seg_e = min(s + timedelta(days=days - 1), e)
        segments.append((s.strftime("%Y-%m-%d"), seg_e.strftime("%Y-%m-%d")))
        s = seg_e + timedelta(days=1)
    return segments

def pull_region_all(region, mp_ids, start, end):
    """分段拉取一个 region 的所有报告数据"""
    segments = date_segments(start, end)
    print(f"\n[{region.upper()}] 分 {len(segments)} 段拉取 {start} → {end}")
    all_rows = []
    
    report_cache_dir = os.path.join(DATA_DIR, "report_cache")
    os.makedirs(report_cache_dir, exist_ok=True)
    
    for i, (seg_start, seg_end) in enumerate(segments):
        cache_file = os.path.join(report_cache_dir, f"{region}_{seg_start}_{seg_end}.tsv")
        
        # 尝试从缓存加载
        if os.path.exists(cache_file):
            with open(cache_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f, delimiter="\t")
                count = 0
                for row in reader:
                    row["_region"] = region
                    all_rows.append(row)
                    count += 1
            print(f"  [{region.upper()}] 段 {i+1}/{len(segments)}: {seg_start}→{seg_end} (缓存, {count}条)")
            continue
        
        print(f"\n  [{region.upper()}] 段 {i+1}/{len(segments)}: {seg_start} → {seg_end}")
        content = pull_report_for_region(region, mp_ids, seg_start, seg_end)
        if content:
            # 保存到缓存
            with open(cache_file, "w", encoding="utf-8") as f:
                f.write(content)
            
            reader = csv.DictReader(io.StringIO(content), delimiter="\t")
            if i == 0 and reader.fieldnames:
                print(f"  报告字段: {reader.fieldnames}")
            count = 0
            for row in reader:
                row["_region"] = region
                all_rows.append(row)
                count += 1
            print(f"  本段: {count} 条")
        else:
            print(f"  本段: 无数据")
        if i < len(segments) - 1:
            time.sleep(2)
    
    return all_rows

# ===== 主逻辑 =====
print("=" * 60)
print("📦 Reports API 拉取 SKU 明细 → 生成备货 Excel")
print("=" * 60)

na_markets = [mp for mp in ["US", "CA", "MX"] if mp in MARKETPLACES]
eu_markets = [mp for mp in ["UK", "DE", "FR", "IT", "ES", "NL", "BE"] if mp in MARKETPLACES]

# 拉取 NA
na_ids = [MARKETPLACES[m]["id"] for m in na_markets]
na_rows = pull_region_all("na", na_ids, "2024-04-07", "2026-04-07")
print(f"  NA 总计: {len(na_rows)} 条")

time.sleep(3)

# 拉取 EU
eu_ids = [MARKETPLACES[m]["id"] for m in eu_markets]
eu_rows = pull_region_all("eu", eu_ids, "2024-04-07", "2026-04-07")
print(f"  EU 总计: {len(eu_rows)} 条")

all_rows = na_rows + eu_rows

print(f"\n总记录数: {len(all_rows)}")

if not all_rows:
    print("⚠️ 没有获取到报告数据，退出")
    exit(1)

# 保存原始 TSV
raw_path = os.path.join(DATA_DIR, "all_orders_report_raw.csv")
if all_rows:
    all_keys = set()
    for row in all_rows:
        all_keys.update(row.keys())
    with open(raw_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=sorted(all_keys), extrasaction="ignore")
        writer.writeheader()
        writer.writerows(all_rows)
    print(f"原始数据已保存: {raw_path}")

# ===== 解析字段 =====
# 打印前 3 条看看字段
print("\n字段列表:")
for k in sorted(all_rows[0].keys()):
    print(f"  {k}: {all_rows[0][k][:80] if all_rows[0][k] else '(空)'}")

# 查找关键字段（不区分大小写）
def find_field(row, *candidates):
    """在 row 中查找匹配的字段名"""
    keys_lower = {k.lower(): k for k in row.keys()}
    for c in candidates:
        if c.lower() in keys_lower:
            return row[keys_lower[c.lower()]]
    return ""

# ===== 汇总 SKU =====
sku_data = defaultdict(lambda: {
    "qty": 0, "revenue": 0.0, "orders": set(), "sites": set(),
    "title": "", "asin": "", "currency": ""
})
site_sku_data = defaultdict(lambda: {"qty": 0, "revenue": 0.0, "title": "", "asin": ""})
monthly_sku = defaultdict(lambda: defaultdict(int))
all_months = set()

for row in all_rows:
    sku = find_field(row, "sku", "seller-sku", "sellersku", "merchant-sku")
    asin = find_field(row, "asin")
    title = find_field(row, "product-name", "item-name", "title", "product name")
    qty_str = find_field(row, "quantity", "qty", "quantity-purchased", "item-qty")
    price_str = find_field(row, "item-price", "item_price", "itemprice", "item price", "total-price", "order-total")
    order_id = find_field(row, "order-id", "amazon-order-id", "orderid")
    purchase_date = find_field(row, "purchase-date", "purchase_date", "purchasedate")
    currency = find_field(row, "currency")
    marketplace = find_field(row, "marketplace", "sales-channel")
    
    try:
        qty = int(float(qty_str)) if qty_str else 0
    except:
        qty = 0
    
    revenue = parse_amount(price_str)
    
    # 确定站点
    site = ""
    mp_lower = marketplace.lower() if marketplace else ""
    mid = find_field(row, "marketplace-id")
    for s, info in MARKETPLACES.items():
        if info["id"] == mid:
            site = s
            break
        if s.lower() in mp_lower or info["id"] in mp_lower:
            site = s
            break
    
    # 确定月份
    month = ""
    if purchase_date:
        try:
            month = datetime.fromisoformat(purchase_date.replace("Z", "+00:00")).strftime("%Y-%m")
        except:
            for fmt in ("%Y-%m-%d %H:%M:%S", "%m/%d/%Y", "%d/%m/%Y"):
                try:
                    month = datetime.strptime(purchase_date[:19], fmt).strftime("%Y-%m")
                    break
                except:
                    pass
    
    if not sku:
        continue
    
    s = sku_data[sku]
    s["qty"] += qty
    s["revenue"] += revenue
    if order_id: s["orders"].add(order_id)
    if site: s["sites"].add(site)
    if not s["title"] and title: s["title"] = title
    if not s["asin"] and asin: s["asin"] = asin
    if not s["currency"] and currency: s["currency"] = currency
    
    if site:
        sk = (site, sku)
        ss = site_sku_data[sk]
        ss["qty"] += qty; ss["revenue"] += revenue
        if not ss["title"] and title: ss["title"] = title
        if not ss["asin"] and asin: ss["asin"] = asin
    
    if month:
        monthly_sku[sku][month] += qty
        all_months.add(month)

sorted_skus = sorted(sku_data.items(), key=lambda x: x[1]["qty"], reverse=True)
all_months = sorted(all_months)

print(f"\n{'='*60}")
print(f"SKU 数量: {len(sorted_skus)}")
print(f"{'='*60}")

# ===== 生成 Excel =====
xlsx_path = os.path.join(DATA_DIR, "SKU_Sales_Summary.xlsx")
wb = openpyxl.Workbook()

# Sheet 1: SKU汇总
ws1 = wb.active
ws1.title = "SKU汇总 (备货用)"
h = ["排名", "SKU", "ASIN", "商品名称", "总销量(件)", "总收入($)", "订单数", "销售站点", "均单价($)", "建议备货量(3个月)"]
ws1.append(h)
for c in ws1[1]:
    c.font = openpyxl.styles.Font(bold=True, color="FFFFFF")
    c.fill = openpyxl.styles.PatternFill("solid", fgColor="4472C4")

for rank, (sku, d) in enumerate(sorted_skus, 1):
    avg = d["revenue"] / d["qty"] if d["qty"] else 0
    # 近3个月平均月销 * 3
    recent_months = [monthly_sku[sku].get(m, 0) for m in all_months[-3:]] if len(all_months) >= 3 else [d["qty"]]
    avg_monthly = sum(recent_months) / len(recent_months)
    suggest_stock = int(avg_monthly * 3 * 1.2)  # 3个月 + 20% buffer
    
    ws1.append([
        rank, sku, d["asin"], d["title"][:100] if d["title"] else "",
        d["qty"], round(d["revenue"], 2), len(d["orders"]),
        ", ".join(sorted(d["sites"])), round(avg, 2), suggest_stock
    ])

for col in ws1.columns:
    mx = max((len(str(c.value or "")) for c in col), default=10)
    ws1.column_dimensions[col[0].column_letter].width = min(mx + 2, 55)
ws1.auto_filter.ref = ws1.dimensions

# Sheet 2: 按站点SKU
ws2 = wb.create_sheet("按站点SKU明细")
h2 = ["站点", "SKU", "ASIN", "商品名称", "销量", "收入($)"]
ws2.append(h2)
for c in ws2[1]:
    c.font = openpyxl.styles.Font(bold=True, color="FFFFFF")
    c.fill = openpyxl.styles.PatternFill("solid", fgColor="4472C4")
for (site, sku), d in sorted(site_sku_data.items(), key=lambda x: (x[0][0], -x[1]["qty"])):
    ws2.append([site, sku, d["asin"], d["title"][:100], d["qty"], round(d["revenue"], 2)])
for col in ws2.columns:
    mx = max((len(str(c.value or "")) for c in col), default=10)
    ws2.column_dimensions[col[0].column_letter].width = min(mx + 2, 55)
ws2.auto_filter.ref = ws2.dimensions

# Sheet 3: 月度销量趋势
ws3 = wb.create_sheet("月度SKU销量趋势")
h3 = ["SKU", "ASIN", "商品名称"] + all_months + ["近3月月均", "建议备货(3月)"]
ws3.append(h3)
for c in ws3[1]:
    c.font = openpyxl.styles.Font(bold=True, color="FFFFFF")
    c.fill = openpyxl.styles.PatternFill("solid", fgColor="4472C4")
for sku, d in sorted_skus:
    row = [sku, d["asin"], (d["title"] or "")[:100]]
    monthly_vals = []
    for m in all_months:
        q = monthly_sku[sku].get(m, 0)
        row.append(q)
        monthly_vals.append(q)
    recent = monthly_vals[-3:] if len(monthly_vals) >= 3 else monthly_vals
    avg_m = sum(recent) / len(recent) if recent else 0
    row.append(round(avg_m, 1))
    row.append(int(avg_m * 3 * 1.2))
    ws3.append(row)
for col in ws3.columns:
    mx = max((len(str(c.value or "")) for c in col), default=10)
    ws3.column_dimensions[col[0].column_letter].width = min(mx + 2, 45)
ws3.auto_filter.ref = ws3.dimensions

wb.save(xlsx_path)

print(f"\n✅ Excel 已生成: {xlsx_path}")
print(f"  Sheet 1: SKU汇总 (备货用) - {len(sorted_skus)} 个 SKU")
print(f"  Sheet 2: 按站点SKU明细 - {len(site_sku_data)} 条")
print(f"  Sheet 3: 月度SKU销量趋势 - {len(all_months)} 个月")

# TOP 20
print(f"\n🏆 TOP 20 SKU (按销量):")
print(f"{'排名':>4} {'SKU':<25} {'ASIN':<12} {'销量':>6} {'收入':>12} {'站点'}")
print("-" * 75)
for i, (sku, d) in enumerate(sorted_skus[:20], 1):
    print(f"{i:>4} {sku[:24]:<25} {d['asin']:<12} {d['qty']:>6} ${d['revenue']:>10,.2f} {','.join(sorted(d['sites']))}")

# SKU 总数统计
total_sku_qty = sum(d["qty"] for _, d in sorted_skus)
total_sku_rev = sum(d["revenue"] for _, d in sorted_skus)
print(f"\n合计: {len(sorted_skus)} 个 SKU, {total_sku_qty} 件, ${total_sku_rev:,.2f}")

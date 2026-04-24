#!/usr/bin/env python3
"""逐单拉取 OrderItems 并生成 SKU 销量 Excel"""
import csv, json, os, requests, time, openpyxl
from collections import defaultdict
from datetime import datetime, timezone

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

def fetch_order_items(order_id, region, marketplace_id):
    token = get_token(region)
    url = f"{ENDPOINTS[region]}/orders/v0/orders/{order_id}/orderItems"
    headers = {"x-amz-access-token": token, "Accept": "application/json"}
    resp = requests.get(url, headers=headers, params={"MarketplaceIds": marketplace_id})
    if resp.status_code == 429:
        wait = int(resp.headers.get("Retry-After", 30))
        print(f"    [RateLimit] wait {wait}s")
        time.sleep(wait)
        return fetch_order_items(order_id, region, marketplace_id)
    if resp.status_code in (400, 403, 404):
        return []
    resp.raise_for_status()
    return resp.json().get("payload", {}).get("OrderItems", [])

# ===== 加载订单 =====
print("=" * 60)
print("📦 逐单拉取 SKU 明细 → 生成 Excel")
print("=" * 60)

orders_by_site = {}
for f in sorted(os.listdir(DATA_DIR)):
    if not f.endswith("_orders.csv"):
        continue
    site = f.replace("_orders.csv", "")
    order_list = []
    with open(os.path.join(DATA_DIR, f), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            oid = row.get("AmazonOrderId", "")
            status = row.get("OrderStatus", "")
            pd = row.get("PurchaseDate", "")
            if oid and status == "Shipped":
                month = ""
                try:
                    month = datetime.fromisoformat(pd.replace("Z", "+00:00")).strftime("%Y-%m")
                except:
                    pass
                order_list.append((oid, month))
    orders_by_site[site] = order_list
    print(f"  {site}: {len(order_list)} 单")

# ===== 加载缓存 =====
cache_file = os.path.join(DATA_DIR, "items_cache.json")
cached_items = {}
if os.path.exists(cache_file):
    with open(cache_file, "r") as f:
        for entry in json.load(f):
            cached_items[entry["order_id"]] = entry["items"]
    print(f"\n  缓存命中: {len(cached_items)} 单")

# ===== 逐单拉取 =====
all_items = []
fetched = 0
errors = 0
last_save = 0

site_order = ["US", "CA", "MX", "UK", "DE", "FR", "IT", "ES", "NL", "BE"]
for site in site_order:
    if site not in orders_by_site:
        continue
    region = MARKETPLACES[site]["region"]
    mp_id = MARKETPLACES[site]["id"]
    orders = orders_by_site[site]
    to_fetch = [(oid, m) for oid, m in orders if oid not in cached_items]

    print(f"\n[{site}] {len(orders)} 单, {len(to_fetch)} 待拉取")
    for i, (oid, month) in enumerate(to_fetch):
        try:
            items = fetch_order_items(oid, region, mp_id)
            cached_items[oid] = items
            fetched += 1
            for it in items:
                all_items.append({
                    "site": site, "order_id": oid, "month": month,
                    "sku": it.get("SellerSKU", ""), "asin": it.get("ASIN", ""),
                    "title": it.get("Title", ""), "qty": int(it.get("QuantityOrdered", 0)),
                    "price": float(it.get("ItemPrice", {}).get("Amount", 0)),
                    "currency": it.get("ItemPrice", {}).get("CurrencyCode", ""),
                })
            if (i + 1) % 100 == 0:
                print(f"  {i+1}/{len(to_fetch)} (累计新拉取 {fetched})")
            if time.time() - last_save > 120:
                with open(cache_file, "w") as f:
                    json.dump([{"order_id": k, "items": v} for k, v in cached_items.items()], f)
                last_save = time.time()
            time.sleep(0.4)
        except Exception as e:
            errors += 1
            print(f"  [ERR] {oid}: {e}")
            tokens.pop(region, None)
            time.sleep(2)

    # 缓存已有的
    for oid, month in orders:
        if oid in cached_items:
            for it in cached_items[oid]:
                all_items.append({
                    "site": site, "order_id": oid, "month": month,
                    "sku": it.get("SellerSKU", ""), "asin": it.get("ASIN", ""),
                    "title": it.get("Title", ""), "qty": int(it.get("QuantityOrdered", 0)),
                    "price": float(it.get("ItemPrice", {}).get("Amount", 0)),
                    "currency": it.get("ItemPrice", {}).get("CurrencyCode", ""),
                })

# 保存缓存
with open(cache_file, "w") as f:
    json.dump([{"order_id": k, "items": v} for k, v in cached_items.items()], f)

print(f"\n明细总数: {len(all_items)} 条, 错误: {errors}")

# ===== 汇总 =====
sku_summary = defaultdict(lambda: {"qty": 0, "revenue": 0.0, "orders": 0, "sites": set(), "title": "", "asin": ""})
site_sku = defaultdict(lambda: {"qty": 0, "revenue": 0.0, "title": "", "asin": ""})
monthly_sku = defaultdict(lambda: defaultdict(int))
all_months = set()

for it in all_items:
    key = it["sku"]
    s = sku_summary[key]
    s["qty"] += it["qty"]; s["revenue"] += it["price"]; s["orders"] += 1
    s["sites"].add(it["site"])
    if not s["title"] and it["title"]: s["title"] = it["title"]
    if not s["asin"] and it["asin"]: s["asin"] = it["asin"]

    sk = (it["site"], it["sku"])
    ss = site_sku[sk]; ss["qty"] += it["qty"]; ss["revenue"] += it["price"]
    if not ss["title"] and it["title"]: ss["title"] = it["title"]
    if not ss["asin"] and it["asin"]: ss["asin"] = it["asin"]

    if it["month"]:
        monthly_sku[it["sku"]][it["month"]] += it["qty"]
        all_months.add(it["month"])

sorted_skus = sorted(sku_summary.items(), key=lambda x: x[1]["qty"], reverse=True)
all_months = sorted(all_months)

# ===== 生成 Excel =====
xlsx_path = os.path.join(DATA_DIR, "SKU_Sales_Summary.xlsx")
wb = openpyxl.Workbook()

# Sheet 1: SKU汇总
ws1 = wb.active
ws1.title = "SKU汇总"
h = ["SKU", "ASIN", "商品名称", "总销量(件)", "总收入($)", "涉及订单数", "销售站点", "均单价($)"]
ws1.append(h)
for c in ws1[1]: c.font = openpyxl.styles.Font(bold=True); c.fill = openpyxl.styles.PatternFill("solid", fgColor="4472C4")
for c in ws1[1]: c.font = openpyxl.styles.Font(bold=True, color="FFFFFF")

for sku, d in sorted_skus:
    avg = d["revenue"] / d["qty"] if d["qty"] else 0
    ws1.append([sku, d["asin"], d["title"][:100], d["qty"], round(d["revenue"], 2), d["orders"], ", ".join(sorted(d["sites"])), round(avg, 2)])
for col in ws1.columns:
    ws1.column_dimensions[col[0].column_letter].width = min(max((len(str(c.value or "")) for c in col), default=10) + 2, 55)
ws1.auto_filter.ref = ws1.dimensions

# Sheet 2: 按站点SKU
ws2 = wb.create_sheet("按站点SKU明细")
h2 = ["站点", "SKU", "ASIN", "商品名称", "销量", "收入($)"]
ws2.append(h2)
for c in ws2[1]: c.font = openpyxl.styles.Font(bold=True, color="FFFFFF"); c.fill = openpyxl.styles.PatternFill("solid", fgColor="4472C4")
for (site, sku), d in sorted(site_sku.items(), key=lambda x: (x[0][0], -x[1]["qty"])):
    ws2.append([site, sku, d["asin"], d["title"][:100], d["qty"], round(d["revenue"], 2)])
for col in ws2.columns:
    ws2.column_dimensions[col[0].column_letter].width = min(max((len(str(c.value or "")) for c in col), default=10) + 2, 55)
ws2.auto_filter.ref = ws2.dimensions

# Sheet 3: 月度SKU销量
ws3 = wb.create_sheet("月度SKU销量趋势")
h3 = ["SKU", "ASIN", "商品名称"] + all_months + ["合计"]
ws3.append(h3)
for c in ws3[1]: c.font = openpyxl.styles.Font(bold=True, color="FFFFFF"); c.fill = openpyxl.styles.PatternFill("solid", fgColor="4472C4")
for sku, d in sorted_skus:
    info = {"asin": d["asin"], "title": d["title"]}
    row = [sku, info["asin"], info["title"][:100]]
    total = 0
    for m in all_months:
        q = monthly_sku[sku].get(m, 0)
        row.append(q); total += q
    row.append(total)
    ws3.append(row)
for col in ws3.columns:
    ws3.column_dimensions[col[0].column_letter].width = min(max((len(str(c.value or "")) for c in col), default=10) + 2, 45)
ws3.auto_filter.ref = ws3.dimensions

wb.save(xlsx_path)
print(f"\n✅ Excel 已保存: {xlsx_path}")
print(f"  Sheet 1: SKU汇总 ({len(sorted_skus)} 个 SKU)")
print(f"  Sheet 2: 按站点SKU明细 ({len(site_sku)} 条)")
print(f"  Sheet 3: 月度SKU销量趋势 ({len(all_months)} 个月)")

# TOP 20
print(f"\n🏆 TOP 20 SKU:")
print(f"{'SKU':<25} {'ASIN':<12} {'销量':>6} {'收入':>12}")
print("-" * 60)
for sku, d in sorted_skus[:20]:
    print(f"{sku[:24]:<25} {d['asin']:<12} {d['qty']:>6} ${d['revenue']:>10,.2f}")

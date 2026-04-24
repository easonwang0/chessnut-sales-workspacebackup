#!/usr/bin/env python3
"""
生成备货计划 Excel：
SKU × 仓库(美国仓/德国仓) × 月度 + 未来预期
"""
import csv, os, json
from collections import defaultdict
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

DATA_DIR = "./sales_data"
RAW_FILE = os.path.join(DATA_DIR, "all_orders_report_raw.csv")

# Marketplace ID → site
MP_TO_SITE = {
    "ATVPDKIKX0DER": "US", "A2EUQ1WTGCTBG2": "CA", "A1AM78C64UM0Y8": "MX",
    "A1F83G8C2ARO7P": "UK", "A1PA6795UKMFR9": "DE", "A13V1IB3VIYZZH": "FR",
    "APJ6JRA9NG5V4": "IT", "A1RKKUPIHCS9HS": "ES", "A1805IZSGTT6HS": "NL",
    "AMEN7PMS3EDWL": "BE",
}
SITE_WH = {
    "US": "美国仓", "CA": "美国仓", "MX": "美国仓",
    "DE": "德国仓", "FR": "德国仓", "IT": "德国仓", "ES": "德国仓",
    "UK": "德国仓", "NL": "德国仓", "BE": "德国仓",
}
SC_SITE = {
    "amazon.com": "US", "amazon.ca": "CA", "amazon.com.mx": "MX",
    "amazon.co.uk": "UK", "amazon.de": "DE", "amazon.fr": "FR",
    "amazon.it": "IT", "amazon.es": "ES", "amazon.nl": "NL",
    "amazon.com.be": "BE",
}
CC_SITE = {"US":"US","CA":"CA","MX":"MX","GB":"UK","DE":"DE","FR":"FR","IT":"IT","ES":"ES","NL":"NL","BE":"BE"}
LEAD = {"美国仓": 45, "德国仓": 70}
MONTH_CN = {f"{i:02d}": f"{i}月" for i in range(1, 13)}

def si(s):
    try: return int(float(str(s)))
    except: return 0

# ===== 读取 =====
print("读取 raw report...")
sku_wh_month = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))  # [wh][sku][month] = qty
sku_info = {}  # [sku] = {asin, title}
sku_wh_total = defaultdict(lambda: defaultdict(int))  # [wh][sku] = total

with open(RAW_FILE, encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        sku = row.get("sku", "").strip()
        if not sku:
            continue
        
        # 判断站点
        site = ""
        sc = (row.get("sales-channel", "") or "").lower()
        for pat, s in SC_SITE.items():
            if pat in sc:
                site = s
                break
        if not site:
            cc = (row.get("ship-country", "") or "").upper()
            site = CC_SITE.get(cc, "")
        if not site:
            region = row.get("_region", "")
            site = "US" if region == "na" else "DE"
        
        wh = SITE_WH.get(site, "美国仓")
        qty = si(row.get("quantity", 0))
        
        # 月份
        pd = row.get("purchase-date", "")
        month = ""
        if pd:
            try:
                month = datetime.fromisoformat(pd.replace("Z", "+00:00")).strftime("%Y-%m")
            except:
                pass
        
        if month:
            sku_wh_month[wh][sku][month] += qty
        sku_wh_total[wh][sku] += qty
        
        asin = (row.get("asin", "") or "").strip()
        title = (row.get("product-name", "") or "").strip()
        if sku not in sku_info:
            sku_info[sku] = {"asin": asin, "title": title if title != "-" else ""}
        else:
            if asin and not sku_info[sku]["asin"]:
                sku_info[sku]["asin"] = asin
            if title and title != "-" and not sku_info[sku]["title"]:
                sku_info[sku]["title"] = title

all_months = sorted(set(m for wh in sku_wh_month for sku in sku_wh_month[wh] for m in sku_wh_month[wh][sku]))
print(f"月份范围: {all_months}")

# 打印汇总
for wh in ["美国仓", "德国仓"]:
    skus = sku_wh_total.get(wh, {})
    total = sum(skus.values())
    print(f"  {wh}: {len(skus)} SKU, {total} 件")

# ===== 构建数据 =====
# 收集所有 SKU
all_skus = set()
for wh in sku_wh_total:
    all_skus.update(sku_wh_total[wh].keys())

sku_sorted = sorted(all_skus, key=lambda s: -sum(sku_wh_total[wh].get(s, 0) for wh in ["美国仓", "德国仓"]))

# 近6个月
recent_6 = all_months[-6:] if len(all_months) >= 6 else all_months

# ===== 生成 Excel =====
print("生成 Excel...")

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "备货计划"

hfont = Font(bold=True, color="FFFFFF", size=10)
hfill = PatternFill("solid", fgColor="4472C4")
subhfill = PatternFill("solid", fgColor="8DB4E2")
data_font = Font(size=10)
total_font = Font(bold=True, color="FFFFFF", size=10)
total_fill = PatternFill("solid", fgColor="4472C4")
wh_fill = PatternFill("solid", fgColor="D6E4F0")
green_fill = PatternFill("solid", fgColor="E2EFDA")
border = Border(left=Side('thin'), right=Side('thin'), top=Side('thin'), bottom=Side('thin'))
center = Alignment(horizontal='center', vertical='center', wrap_text=True)
left_a = Alignment(horizontal='left', vertical='center', wrap_text=True)

future_months = ["2026-04", "2026-05", "2026-06", "2026-07", "2026-08"]
future_labels = ["4月", "5月", "6月", "7月", "8月"]

# 表头
headers = [
    "SKU", "ASIN", "商品名称", "仓库", "交期(天)",
    "2年总销量", "月均销量", "近6月月均",
]
for m in recent_6:
    mm = m.split("-")[1]
    headers.append(f"{MONTH_CN.get(mm, mm)}实际")
for fl in future_labels:
    headers.append(f"{fl}预期销量")
    headers.append(f"{fl}需交付")

ws.append(headers)
for cell in ws[1]:
    cell.font = hfont; cell.fill = hfill; cell.alignment = center; cell.border = border

# 列宽
ws.column_dimensions['A'].width = 22
ws.column_dimensions['B'].width = 14
ws.column_dimensions['C'].width = 35
ws.column_dimensions['D'].width = 10
ws.column_dimensions['E'].width = 10
for i in range(5, len(headers) + 1):
    ws.column_dimensions[get_column_letter(i)].width = 11

# 需交付列绿色背景
for i in range(5):
    col_idx = 8 + len(recent_6) + 2 + i * 2
    if col_idx <= len(headers):
        ws.cell(row=1, column=col_idx).fill = green_fill

ws.freeze_panes = "I2"

# 数据行
for sku in sku_sorted:
    info = sku_info.get(sku, {"asin": "", "title": ""})
    
    for wh in ["美国仓", "德国仓"]:
        total = sku_wh_total[wh].get(sku, 0)
        if total == 0:
            continue
        
        months_data = sku_wh_month[wh].get(sku, {})
        lead = LEAD[wh]
        avg_24 = total / 24
        recent_vals = [months_data.get(m, 0) for m in recent_6]
        ravg = sum(recent_vals) / len(recent_vals) if recent_vals else avg_24
        
        # 未来预期: 近6月均值 × 增长系数(逐步增长)
        growth = [1.0, 1.03, 1.06, 1.10, 1.15]
        expected = [max(0, round(ravg * g)) for g in growth]
        lead_factor = max(1, round(lead / 30))  # 45→2, 70→2
        delivery = [e * lead_factor for e in expected]
        
        row = [
            sku, info["asin"], (info["title"] or "")[:40],
            wh, lead, total, round(avg_24, 1), round(ravg, 1),
        ]
        for m in recent_6:
            row.append(months_data.get(m, 0))
        for i in range(5):
            row.append(expected[i])
            row.append(delivery[i])
        
        ws.append(row)
        r = ws.max_row
        for c in range(1, len(row) + 1):
            cell = ws.cell(row=r, column=c)
            cell.font = data_font; cell.border = border
            cell.alignment = center if c >= 5 else left_a
        ws.cell(row=r, column=4).fill = wh_fill
        for i in range(5):
            dc = 8 + len(recent_6) + 2 + i * 2
            ws.cell(row=r, column=dc).fill = green_fill

# ===== Sheet 2: 仓库汇总 =====
ws2 = wb.create_sheet("仓库汇总")
h2 = ["仓库", "SKU数", "总销量", "月均"] + \
     [f"{fl}预期" for fl in future_labels] + \
     [f"{fl}交付" for fl in future_labels]
ws2.append(h2)
for cell in ws2[1]:
    cell.font = hfont; cell.fill = hfill; cell.alignment = center; cell.border = border

for wh in ["美国仓", "德国仓"]:
    wh_skus = sku_wh_total.get(wh, {})
    wh_total = sum(wh_skus.values())
    wh_avg = wh_total / 24
    wh_recent = [sum(sku_wh_month[wh].get(s, {}).get(m, 0) for s in wh_skus) for m in recent_6]
    wh_ravg = sum(wh_recent) / len(wh_recent) if wh_recent else wh_avg
    
    growth = [1.0, 1.03, 1.06, 1.10, 1.15]
    lead = LEAD[wh]
    lf = max(1, round(lead / 30))
    
    exps = [max(0, round(wh_ravg * g)) for g in growth]
    dels = [e * lf for e in exps]
    
    row = [wh, len(wh_skus), wh_total, round(wh_avg, 1)] + exps + dels
    ws2.append(row)
    for cell in ws2[ws2.max_row]:
        cell.font = data_font; cell.fill = wh_fill; cell.alignment = center; cell.border = border

# 合计行
ws2.append(["合计",
            sum(ws2.cell(row=r, column=2).value or 0 for r in range(2, ws2.max_row + 1)),
            sum(ws2.cell(row=r, column=3).value or 0 for r in range(2, ws2.max_row + 1)),
            ""] +
           [sum(ws2.cell(row=r, column=c).value or 0 for r in range(2, ws2.max_row)) for c in range(5, ws2.max_column + 1)])
for cell in ws2[ws2.max_row]:
    cell.font = total_font; cell.fill = total_fill; cell.alignment = center; cell.border = border

for col in ws2.columns:
    ws2.column_dimensions[col[0].column_letter].width = max(12, min(16, len(str(col[0].value or "")) + 3))

# ===== Sheet 3: 月度趋势 =====
ws3 = wb.create_sheet("月度趋势")
h3 = ["SKU", "ASIN", "仓库"] + all_months + ["合计", "月均"]
ws3.append(h3)
for cell in ws3[1]:
    cell.font = hfont; cell.fill = hfill; cell.alignment = center; cell.border = border

for sku in sku_sorted[:30]:
    info = sku_info.get(sku, {"asin": "", "title": ""})
    for wh in ["美国仓", "德国仓"]:
        months_data = sku_wh_month[wh].get(sku, {})
        if not months_data and sku_wh_total[wh].get(sku, 0) == 0:
            continue
        row = [sku, info["asin"], wh]
        total = 0
        for m in all_months:
            q = months_data.get(m, 0)
            row.append(q)
            total += q
        row.append(total)
        row.append(round(total / max(1, len(all_months)), 1))
        ws3.append(row)
        for cell in ws3[ws3.max_row]:
            cell.font = data_font; cell.border = border; cell.alignment = center

for col in ws3.columns:
    ws3.column_dimensions[col[0].column_letter].width = max(10, min(14, len(str(col[0].value or "")) + 3))

# 保存
out = os.path.join(DATA_DIR, "SKU_备货计划.xlsx")
wb.save(out)

# ===== 摘要 =====
print(f"\n{'='*70}")
print(f"✅ 备货计划已生成: {out}")
print(f"{'='*70}")
print(f"  Sheet 1: 备货计划 (SKU × 仓库 × 月度 + 未来5月预期/交付)")
print(f"  Sheet 2: 仓库汇总 (美国仓 vs 德国仓)")
print(f"  Sheet 3: 月度趋势 (TOP 30 SKU)")

print(f"\n📊 仓库汇总:")
for r in range(2, ws2.max_row + 1):
    vals = [ws2.cell(row=r, column=c).value for c in range(1, min(ws2.max_column + 1, 13))]
    print(f"  {vals[0]:>8} | SKU: {vals[1]:>3} | 总量: {vals[2]:>6} | 月均: {str(vals[3]):>7} | "
          f"4月预期:{vals[4] or 0:>5} 交付:{vals[5] or 0:>5} | "
          f"5月预期:{vals[6] or 0:>5} 交付:{vals[7] or 0:>5} | "
          f"6月预期:{vals[8] or 0:>5} 交付:{vals[9] or 0:>5}")

print(f"\n🏆 TOP 10 SKU:")
print(f"{'SKU':<22} {'ASIN':<12} {'美国仓':>6} {'德国仓':>6} {'合计':>6}")
print("-" * 60)
for sku in sku_sorted[:10]:
    us = sku_wh_total["美国仓"].get(sku, 0)
    de = sku_wh_total["德国仓"].get(sku, 0)
    asin = sku_info.get(sku, {}).get("asin", "")
    print(f"{sku:<22} {asin:<12} {us:>6} {de:>6} {us+de:>6}")

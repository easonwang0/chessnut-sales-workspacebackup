#!/usr/bin/env python3
"""Sheet3 重做: 同SKU美/德仓同行 + 月度合计"""
import csv, os
from collections import defaultdict
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

RAW = "./sales_data/all_orders_report_raw.csv"

SITE_WH = {"US":"美国仓","CA":"美国仓","MX":"美国仓",
           "DE":"德国仓","FR":"德国仓","IT":"德国仓","ES":"德国仓",
           "UK":"德国仓","NL":"德国仓","BE":"德国仓"}
SC_SITE = {"amazon.com":"US","amazon.ca":"CA","amazon.com.mx":"MX",
           "amazon.co.uk":"UK","amazon.de":"DE","amazon.fr":"FR",
           "amazon.it":"IT","amazon.es":"ES","amazon.nl":"NL","amazon.com.be":"BE"}
CC_SITE = {"US":"US","CA":"CA","MX":"MX","GB":"UK","DE":"DE","FR":"FR","IT":"IT","ES":"ES","NL":"NL","BE":"BE"}

def si(s):
    try: return int(float(s))
    except: return 0

# ===== 读取 =====
monthly = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))  # [wh][sku][month]=qty
sku_info = {}
sku_total = defaultdict(lambda: defaultdict(int))  # [wh][sku]=total

with open(RAW, encoding="utf-8") as f:
    for row in csv.DictReader(f):
        sku = row.get("sku","").strip()
        if not sku: continue
        
        site = ""
        sc = (row.get("sales-channel","") or "").lower()
        for pat,s in SC_SITE.items():
            if pat in sc: site=s; break
        if not site:
            cc = (row.get("ship-country","") or "").upper()
            site = CC_SITE.get(cc,"")
        if not site:
            site = "US" if row.get("_region","") == "na" else "DE"
        
        wh = SITE_WH.get(site, "美国仓")
        qty = si(row.get("quantity","0"))
        
        month = ""
        pd = row.get("purchase-date","")
        if pd:
            try: month = datetime.fromisoformat(pd.replace("Z","+00:00")).strftime("%Y-%m")
            except: pass
        
        if month: monthly[wh][sku][month] += qty
        sku_total[wh][sku] += qty
        
        if sku not in sku_info:
            sku_info[sku] = {"asin": row.get("asin",""), "title": (row.get("product-name","") or "").strip()}

all_months = sorted(set(m for wh in monthly for s in monthly[wh] for m in monthly[wh][s]))
all_skus = set(s for wh in sku_total for s in sku_total[wh])
sku_sorted = sorted(all_skus, key=lambda s: -(sku_total["美国仓"].get(s,0)+sku_total["德国仓"].get(s,0)))

# ===== 生成 Sheet 3 =====
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "月度趋势"

hfont = Font(bold=True, color="FFFFFF", size=10)
hfill = PatternFill("solid", fgColor="4472C4")
subhfill = Font(bold=True, size=10)
subh_bg = PatternFill("solid", fgColor="D6E4F0")
data_font = Font(size=10)
total_font = Font(bold=True, color="FFFFFF", size=10)
total_bg = PatternFill("solid", fgColor="4472C4")
grand_bg = PatternFill("solid", fgColor="2F75B6")
border = Border(left=Side('thin'), right=Side('thin'), top=Side('thin'), bottom=Side('thin'))
center = Alignment(horizontal='center', vertical='center', wrap_text=True)
left_a = Alignment(horizontal='left', vertical='center', wrap_text=True)

# 表头行
MCN = {f"{i:02d}":f"{i}月" for i in range(1,13)}
head1 = ["SKU", "ASIN", "商品名称"]
head2 = ["", "", ""]
# 月列: 每月3子列(美国仓/德国仓/小计)
for m in all_months:
    mm = m.split("-")[1]
    label = f"{m[:4]}年{MCN.get(mm,mm)}"
    head1.extend([label, "", ""])
    head2.extend(["美国仓", "德国仓", "小计"])

# 最后加合计
head1.extend(["合计", "", ""])
head2.extend(["美国仓", "德国仓", "总计"])

ws.append(head1)
ws.append(head2)

# 合并表头第1行的月份单元格
for i in range(4, len(head1), 3):
    ws.merge_cells(start_row=1, start_column=i, end_row=1, end_column=i+2)

# 样式
for cell in ws[1]:
    cell.font = hfont; cell.fill = hfill; cell.alignment = center; cell.border = border
for cell in ws[2]:
    cell.font = Font(bold=True, color="FFFFFF", size=9)
    cell.fill = PatternFill("solid", fgColor="8DB4E2")
    cell.alignment = center; cell.border = border

ws.column_dimensions['A'].width = 22
ws.column_dimensions['B'].width = 14
ws.column_dimensions['C'].width = 25
for i in range(4, len(head2) + 1):
    ws.column_dimensions[get_column_letter(i)].width = 9

ws.freeze_panes = "D3"

# 数据行
prev_wh_separator = False
grand_us = defaultdict(int)
grand_de = defaultdict(int)

for sku in sku_sorted:
    info = sku_info.get(sku, {"asin":"","title":""})
    us_total = sku_total["美国仓"].get(sku, 0)
    de_total = sku_total["德国仓"].get(sku, 0)
    us_months = monthly["美国仓"].get(sku, {})
    de_months = monthly["德国仓"].get(sku, {})
    
    row = [sku, info["asin"], (info["title"] or "")[:30]]
    
    row_us_total = 0
    row_de_total = 0
    
    for m in all_months:
        uq = us_months.get(m, 0)
        dq = de_months.get(m, 0)
        row.extend([uq if uq else "", dq if dq else "", uq+dq])
        row_us_total += uq
        row_de_total += dq
        grand_us[m] += uq
        grand_de[m] += dq
    
    # 合计列
    row.extend([row_us_total if row_us_total else "", row_de_total if row_de_total else "", row_us_total+row_de_total])
    
    ws.append(row)
    r = ws.max_row
    for c in range(1, len(row)+1):
        cell = ws.cell(row=r, column=c)
        cell.font = data_font; cell.border = border
        cell.alignment = center if c >= 4 else left_a
    # 美国仓浅蓝, 德国仓浅绿
    for i in range(len(all_months)):
        base = 4 + i * 3
        ws.cell(row=r, column=base).fill = PatternFill("solid", fgColor="DAEEF3")   # 美国仓淡蓝
        ws.cell(row=r, column=base+1).fill = PatternFill("solid", fgColor="E2EFDA") # 德国仓淡绿
    # 合计列
    ws.cell(row=r, column=4+len(all_months)*3).fill = PatternFill("solid", fgColor="FFF2CC")  # 淡黄

# ===== 合计行 =====
total_row = ["合计", "", ""]
for m in all_months:
    total_row.extend(["", "", grand_us[m]+grand_de[m]])
total_row.extend(["", "", sum(grand_us.values())+sum(grand_de.values())])
ws.append(total_row)
r = ws.max_row
for c in range(1, len(total_row)+1):
    cell = ws.cell(row=r, column=c)
    cell.font = total_font; cell.fill = total_bg; cell.alignment = center; cell.border = border

# ===== Grand Total 行（更醒目）=====
grand_row = ["总计", "", ""]
for m in all_months:
    gu = grand_us[m]
    gd = grand_de[m]
    grand_row.extend([gu if gu else "", gd if gd else "", gu+gd])
gu_total = sum(grand_us.values())
gd_total = sum(grand_de.values())
grand_row.extend([gu_total, gd_total, gu_total+gd_total])
ws.append(grand_row)
r = ws.max_row
for c in range(1, len(grand_row)+1):
    cell = ws.cell(row=r, column=c)
    cell.font = Font(bold=True, color="FFFFFF", size=11); cell.fill = grand_bg
    cell.alignment = center; cell.border = border

# 保存
out = "./sales_data/SKU_月度趋势_按仓汇总.xlsx"
wb.save(out)

print(f"✅ 已生成: {out}")
print(f"  {len(sku_sorted)} SKU × {len(all_months)} 月")
print(f"  每月3子列: 美国仓 | 德国仓 | 小计")
print(f"\n📊 合计行预览:")
print(f"{'月份':>10} {'美国仓':>6} {'德国仓':>6} {'合计':>6}")
for m in all_months[-6:]:
    print(f"  {m}: {grand_us[m]:>6} {grand_de[m]:>6} {grand_us[m]+grand_de[m]:>6}")
print(f"  {'总计'}: {gu_total:>6} {gd_total:>6} {gu_total+gd_total:>6}")

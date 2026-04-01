
#!/usr/bin/env python3
"""
GSC 关键词差距分析
"""
import os
import requests
from google.oauth2 import service_account
from googleapiclient.discovery import build
from datetime import datetime, timedelta

KEY_FILE = '/root/.openclaw/workspace/google-credentials.json'

def get_gsc_data(start_date, end_date, row_limit=100):
    """从 GSC 获取关键词数据"""
    credentials = service_account.Credentials.from_service_account_file(KEY_FILE)
    scoped = credentials.with_scopes(['https://www.googleapis.com/auth/webmasters.readonly'])
    service = build('webmasters', 'v3', credentials=scoped)
    
    request = {
        'startDate': start_date,
        'endDate': end_date,
        'dimensions': ['query', 'page'],
        'rowLimit': row_limit
    }
    
    try:
        response = service.searchanalytics().query(siteUrl='sc-domain:chessnutech.com', body=request).execute()
        return response
    except Exception as e:
        print(f"GSC Error: {e}")
        return None

def analyze_gsc():
    print("=" * 90)
    print("B. GSC 关键词差距分析")
    print("=" * 90)
    print(f"分析周期: 过去 30 天")
    print(f"目标站点: chessnutech.com")
    print("-" * 90)
    
    # 获取过去30天数据
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    
    response = get_gsc_data(start_date, end_date, 200)
    
    if not response or 'rows' not in response:
        print("❌ 无法获取 GSC 数据")
        return
    
    rows = response.get('rows', [])
    
    # 分类分析
    high_impr_low_ctr = []  # 高展示低点击（优化空间大）
    brand_keywords = []     # 品牌词
    product_keywords = []   # 产品词
    category_keywords = []  # 品类词
    
    print("\n📊 一、高展示低点击关键词 (优化机会)")
    print("-" * 70)
    print(f"{'关键词':<35} | {'展示':<8} | {'点击':<6} | {'CTR':<6} | {'位置'}")
    print("-" * 70)
    
    for row in rows:
        query = row['keys'][0]
        clicks = row['clicks']
        impr = row['impressions']
        ctr = row['ctr'] * 100
        pos = row['position']
        
        # 高展示低点击：展示>100，CTR<5%
        if impr > 100 and ctr < 5:
            high_impr_low_ctr.append({
                'query': query,
                'impr': impr,
                'clicks': clicks,
                'ctr': ctr,
                'pos': pos
            })
        
        # 品牌词
        if 'chessnut' in query.lower() or 'chess nut' in query.lower():
            brand_keywords.append(row)
        # 产品词
        elif any(p in query.lower() for p in ['evo', 'move', 'air', 'pro']):
            product_keywords.append(row)
        # 品类词
        elif any(p in query.lower() for p in ['smart chess', 'electronic chess', 'ai chess']):
            category_keywords.append(row)
    
    # 按展示排序
    high_impr_low_ctr.sort(key=lambda x: x['impr'], reverse=True)
    
    for item in high_impr_low_ctr[:10]:
        print(f"{item['query']:<35} | {item['impr']:<8} | {item['clicks']:<6} | {item['ctr']:.1f}% | {item['pos']:.1f}")
    
    print(f"\n共发现 {len(high_impr_low_ctr)} 个高展示低点击关键词")
    
    # 品牌词分析
    print("\n\n📊 二、品牌词表现")
    print("-" * 70)
    brand_keywords.sort(key=lambda x: x['clicks'], reverse=True)
    print(f"{'关键词':<35} | {'点击':<8} | {'展示':<8} | {'CTR':<6} | {'位置'}")
    print("-" * 70)
    
    for row in brand_keywords[:10]:
        query = row['keys'][0]
        clicks = row['clicks']
        impr = row['impressions']
        ctr = row['ctr'] * 100
        pos = row['position']
        print(f"{query:<35} | {clicks:<8} | {impr:<8} | {ctr:.1f}% | {pos:.1f}")
    
    # 产品词分析
    print("\n\n📊 三、产品词表现")
    print("-" * 70)
    product_keywords.sort(key=lambda x: x['clicks'], reverse=True)
    print(f"{'关键词':<35} | {'点击':<8} | {'展示':<8} | {'CTR':<6} | {'位置'}")
    print("-" * 70)
    
    for row in product_keywords[:10]:
        query = row['keys'][0]
        clicks = row['clicks']
        impr = row['impressions']
        ctr = row['ctr'] * 100
        pos = row['position']
        print(f"{query:<35} | {clicks:<8} | {impr:<8} | {ctr:.1f}% | {pos:.1f}")
    
    # 品类词分析
    print("\n\n📊 四、品类词表现")
    print("-" * 70)
    category_keywords.sort(key=lambda x: x['clicks'], reverse=True)
    print(f"{'关键词':<35} | {'点击':<8} | {'展示':<8} | {'CTR':<6} | {'位置'}")
    print("-" * 70)
    
    for row in category_keywords[:10]:
        query = row['keys'][0]
        clicks = row['clicks']
        impr = row['impressions']
        ctr = row['ctr'] * 100
        pos = row['position']
        print(f"{query:<35} | {clicks:<8} | {impr:<8} | {ctr:.1f}% | {pos:.1f}")
    
    # 总结
    print("\n" + "=" * 90)
    print("B. 总结与建议")
    print("=" * 90)
    
    # 计算各类占比
    total_clicks = sum(r['clicks'] for r in rows)
    brand_clicks = sum(r['clicks'] for r in brand_keywords)
    product_clicks = sum(r['clicks'] for r in product_keywords)
    category_clicks = sum(r['clicks'] for r in category_keywords)
    
    print(f"\n📈 点击来源分布:")
    print(f"  - 品牌词: {brand_clicks} ({brand_clicks/total_clicks*100:.1f}%)")
    print(f"  - 产品词: {product_clicks} ({product_clicks/total_clicks*100:.1f}%)")
    print(f"  - 品类词: {category_clicks} ({category_clicks/total_clicks*100:.1f}%)")
    print(f"  - 其他:   {total_clicks - brand_clicks - product_clicks - category_clicks} ({100 - (brand_clicks+product_clicks+category_clicks)/total_clicks*100:.1f}%)")
    
    print(f"\n💡 建议:")
    if brand_clicks / total_clicks > 0.5:
        print("  - 品牌词占比过高，建议加大品类词和长尾词的投放力度")
    if len(high_impr_low_ctr) > 20:
        print(f"  - 发现 {len(high_impr_low_ctr)} 个高展示低点击关键词，建议优化 Meta 和落地页内容")
    
    print("\n" + "=" * 90)

if __name__ == "__main__":
    analyze_gsc()

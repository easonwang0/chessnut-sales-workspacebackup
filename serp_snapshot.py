
#!/usr/bin/env python3
"""
竞品 SERP 快照分析 - ChessUp vs GoChess vs SquareOff
"""
import os
import requests
import json
from datetime import datetime

SERP_API_KEY = "56b362d43953ae645bfbc6a704a27645ec40485b9dfead0a95b3bb39135daeb8"
COMPETITORS = ["chessup", "gochess", "square off"]
TARGET_DOMAIN = "chessnutech.com"

def get_serp_snapshot(query, domain):
    """获取特定域名在某个关键词下的 SERP 排名"""
    params = {
        "engine": "google",
        "q": query,
        "location": "United States",
        "hl": "en",
        "gl": "us",
        "num": 10,  # 前10个结果
        "api_key": SERP_API_KEY
    }
    
    try:
        response = requests.get("https://serpapi.com/search", params=params, timeout=30)
        data = response.json()
        
        results = []
        for i, item in enumerate(data.get('organic_results', []), 1):
            link = item.get('link', '')
            title = item.get('title', '')
            snippet = item.get('snippet', '')[:100]
            rank = i
            
            # 检查是否包含目标域名
            is_target = 1 if TARGET_DOMAIN in link else 0
            
            results.append({
                'rank': rank,
                'title': title,
                'link': link,
                'snippet': snippet,
                'is_target': is_target
            })
        
        return {
            'query': query,
            'domain': domain,
            'results': results,
            'target_rank': next((r['rank'] for r in results if r['is_target']), None)
        }
    except Exception as e:
        return {'query': query, 'error': str(e)}

def analyze_competitors_brand():
    """分析竞品品牌词 SERP 情况"""
    print("=" * 90)
    print("A. 竞品 SERP 快照分析 - 品牌词搜索结果")
    print("=" * 90)
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"目标站点: {TARGET_DOMAIN}")
    print("-" * 90)
    
    for comp in COMPETITORS:
        print(f"\n🔍 搜索词: [{comp}]")
        print("-" * 50)
        
        result = get_serp_snapshot(comp, comp)
        
        if 'error' in result:
            print(f"❌ 错误: {result['error']}")
            continue
        
        # 打印前10个自然结果
        for r in result['results']:
            marker = "🎯" if r['is_target'] else "  "
            domain = r['link'].split('/')[2] if 'http' in r['link'] else r['link']
            print(f"{marker} #{r['rank']:2d} | {domain[:40]:<40} | {r['title'][:50]}")
        
        # 目标站点排名
        target_rank = result.get('target_rank')
        if target_rank:
            print(f"\n✅ {TARGET_DOMAIN} 在 [{comp}] 搜索结果中排名: #{target_rank}")
        else:
            print(f"\n❌ {TARGET_DOMAIN} 未进入 [{comp}] 搜索结果前10名")
    
    print("\n" + "=" * 90)

def analyze_smart_chess_market():
    """分析核心品类词 SERP 情况"""
    print("\n" + "=" * 90)
    print("A2. 核心品类词 SERP 分析")
    print("=" * 90)
    
    keywords = [
        "smart chess board",
        "electronic chess board",
        "AI chess board",
        "best chess board online"
    ]
    
    for kw in keywords:
        print(f"\n🔍 搜索词: [{kw}]")
        print("-" * 50)
        
        result = get_serp_snapshot(kw, kw)
        
        if 'error' in result:
            print(f"❌ 错误: {result['error']}")
            continue
        
        for r in result['results'][:5]:  # 只显示前5
            marker = "🎯" if r['is_target'] else "  "
            domain = r['link'].split('/')[2] if 'http' in r['link'] else r['link']
            print(f"{marker} #{r['rank']:2d} | {domain[:35]:<35}")
        
        target_rank = result.get('target_rank')
        if target_rank:
            print(f"✅ {TARGET_DOMAIN} 排名: #{target_rank}")
        else:
            print(f"❌ 未进前10")
    
    print("\n" + "=" * 90)

if __name__ == "__main__":
    print("\n🚀 开始竞品 SERP 快照分析...\n")
    analyze_competitors_brand()
    analyze_smart_chess_market()
    print("\n✅ 分析完成!")

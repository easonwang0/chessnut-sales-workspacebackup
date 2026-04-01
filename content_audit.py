#!/usr/bin/env python3
"""
竞品首页内容结构审计 - H1/H2/Meta/CTA 分析
"""
import os
import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime

def analyze_page_structure(url, name):
    """分析单个页面的结构"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        result = {
            'name': name,
            'url': url,
            'title': '',
            'meta_desc': '',
            'h1_count': 0,
            'h2_count': 0,
            'h1_texts': [],
            'h2_texts': [],
            'cta_buttons': [],
            'word_count': 0,
            'images_count': 0,
            'links_count': 0
        }
        
        # Title
        title_tag = soup.find('title')
        if title_tag:
            result['title'] = title_tag.get_text().strip()[:100]
        
        # Meta Description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            result['meta_desc'] = meta_desc.get('content', '')[:200]
        
        # H1/H2
        h1_tags = soup.find_all('h1')
        result['h1_count'] = len(h1_tags)
        result['h1_texts'] = [h.get_text().strip()[:60] for h in h1_tags[:3]]
        
        h2_tags = soup.find_all('h2')
        result['h2_count'] = len(h2_tags)
        result['h2_texts'] = [h.get_text().strip()[:60] for h in h2_tags[:5]]
        
        # CTA Buttons (常见 class 名)
        cta_keywords = ['buy', 'shop', 'order', 'cta', 'add to cart', 'primary']
        cta_texts = set()
        
        # Find button and a tags with CTA-like classes or hrefs
        for elem in soup.find_all(['button', 'a']):
            classes = elem.get('class', [])
            href = elem.get('href', '')
            text = elem.get_text().strip()
            
            if text and len(text) < 50:
                classes_str = str(classes).lower()
                if any(kw in classes_str for kw in cta_keywords) or '/products/' in str(href) or '/cart' in str(href):
                    cta_texts.add(text)
        
        result['cta_buttons'] = list(cta_texts)[:5]
        
        # 基础统计
        result['word_count'] = len(soup.get_text())
        result['images_count'] = len(soup.find_all('img'))
        result['links_count'] = len(soup.find_all('a'))
        
        return result
        
    except Exception as e:
        return {'name': name, 'error': str(e)}

def compare_structs():
    print("=" * 100)
    print("C. 竞品首页内容结构审计")
    print("=" * 100)
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 100)
    
    sites = [
        ("https://www.chessnutech.com", "Chessnut (你)"),
        ("https://playchessup.com", "ChessUp"),
        ("https://squareoffnow.com", "SquareOff"),
        ("https://particula-tech.com/pages/gochess", "GoChess")
    ]
    
    results = []
    
    for url, name in sites:
        print(f"\n🔍 正在分析: {name}")
        result = analyze_page_structure(url, name)
        results.append(result)
        print(f"   ✅ 完成")
    
    # 对比表格
    print("\n" + "=" * 100)
    print("结构对比总览")
    print("=" * 100)
    print(f"{'站点':<20} | {'Title':<35} | {'H1':<3} | {'H2':<4} | {'CTA数':<5} | {'字数':<8} | {'图片':<6}")
    print("-" * 100)
    
    for r in results:
        if 'error' in r:
            print(f"{r['name']:<20} | Error: {r['error'][:30]}")
        else:
            title = r['title'][:32] + '...' if len(r['title']) > 35 else r['title']
            print(f"{r['name']:<20} | {title:<35} | {r['h1_count']:<3} | {r['h2_count']:<4} | {len(r['cta_buttons']):<5} | {r['word_count']:<8} | {r['images_count']:<6}")
    
    # 详细分析
    print("\n" + "=" * 100)
    print("各站首页核心信息")
    print("=" * 100)
    
    for r in results:
        if 'error' in r:
            continue
            
        print(f"\n{'='*60}")
        print(f"📌 {r['name']}")
        print(f"{'='*60}")
        
        print(f"\n🏷️  Title:")
        print(f"   {r['title']}")
        
        print(f"\n📝  Meta Description:")
        print(f"   {r['meta_desc'][:150]}...")
        
        print(f"\n🅰️  H1 标题 ({r['h1_count']}个):")
        for h1 in r['h1_texts']:
            print(f"   • {h1}")
        
        print(f"\n🅱️  H2 标题 (前5个):")
        for h2 in r['h2_texts']:
            print(f"   • {h2}")
        
        print(f"\n🔘 CTA 按钮 ({len(r['cta_buttons'])}个):")
        for cta in r['cta_buttons'][:3]:
            print(f"   • {cta}")
    
    # 优劣势分析
    print("\n" + "=" * 100)
    print("C. 总结：Chessnut vs 竞品结构优劣势")
    print("=" * 100)
    
    # 找出最强项
    max_words = max(r['word_count'] for r in results if 'error' not in r)
    max_images = max(r['images_count'] for r in results if 'error' not in r)
    max_cta = max(len(r['cta_buttons']) for r in results if 'error' not in r)
    
    chessnut = next((r for r in results if 'Chessnut' in r['name']), None)
    
    if chessnut:
        print(f"\n📊 Chessnut 现状:")
        print(f"  - 页面字数: {chessnut['word_count']} ({'中等' if chessnut['word_count'] < 5000 else '较长'})")
        print(f"  - 图片数量: {chessnut['images_count']} ({'丰富' if chessnut['images_count'] > 10 else '偏少'})")
        print(f"  - CTA 数量: {len(chessnut['cta_buttons'])} ({'充足' if len(chessnut['cta_buttons']) >= 3 else '偏少'})")
        print(f"  - H2 结构: {chessnut['h2_count']} 个段落标题 ({'结构清晰' if chessnut['h2_count'] >= 5 else '需加强'})")
    
    print(f"\n💡 建议:")
    
    # 找出差距
    for r in results:
        if 'ChessUp' in r['name'] or 'SquareOff' in r['name']:
            print(f"\n🔍 对手亮点 ({r['name']}):")
            if r['word_count'] > chessnut['word_count'] * 1.5:
                print(f"  - 内容更丰富 (字数多 {r['word_count'] - chessnut['word_count']})")
            if r['images_count'] > chessnut['images_count'] * 1.5:
                print(f"  - 视觉更丰富 (图片多 {r['images_count'] - chessnut['images_count']})")
            if r['h2_count'] > chessnut['h2_count'] * 1.5:
                print(f"  - 结构更清晰 (H2 多 {r['h2_count'] - chessnut['h2_count']})")
    
    print("\n" + "=" * 100)

if __name__ == "__main__":
    compare_structs()
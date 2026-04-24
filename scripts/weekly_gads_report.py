#!/usr/bin/env python3
"""Weekly Google Ads Performance Analysis - April 3, 2026"""

import sys, os
sys.path.insert(0, '/root/.openclaw/workspace/skills/google-ads')
sys.path.insert(0, '/root/.openclaw/workspace/skills/google-ads/scripts')

from config import get_config, Config
from google_ads_client import GoogleAdsClientWrapper
from datetime import datetime, timedelta
import json

def query_campaign_by_name(client_wrapper, campaign_name_contains, start_date, end_date):
    """Query detailed campaign metrics by name pattern"""
    try:
        customer_id = client_wrapper.config.customer_id
        ga_service = client_wrapper.client.get_service('GoogleAdsService')
        
        query = f"""
            SELECT
                campaign.id,
                campaign.name,
                campaign.status,
                campaign.advertising_channel_type,
                campaign.bidding_strategy_type,
                campaign.target_roas.target_roas,
                campaign.target_cpa.target_cpa_micros,
                metrics.impressions,
                metrics.clicks,
                metrics.cost_micros,
                metrics.conversions,
                metrics.conversions_value,
                metrics.ctr,
                metrics.average_cpc,
                metrics.cost_per_conversion,
                metrics.all_conversions_value,
                metrics.value_per_conversion,
                metrics.search_impression_share,
                metrics.search_budget_lost_impression_share,
                metrics.search_rank_lost_impression_share,
                segments.date
            FROM campaign
            WHERE segments.date BETWEEN '{start_date}' AND '{end_date}'
            AND campaign.name LIKE '%{campaign_name_contains}%'
            ORDER BY segments.date ASC
        """
        
        response = ga_service.search(customer_id=customer_id, query=query)
        return list(response)
    except Exception as e:
        print(f"Error querying {campaign_name_contains}: {e}")
        return []

def query_all_campaigns_detailed(client_wrapper, start_date, end_date):
    """Query all campaigns with daily breakdown"""
    try:
        customer_id = client_wrapper.config.customer_id
        ga_service = client_wrapper.client.get_service('GoogleAdsService')
        
        query = f"""
            SELECT
                campaign.id,
                campaign.name,
                campaign.status,
                campaign.advertising_channel_type,
                campaign.bidding_strategy_type,
                campaign.target_roas.target_roas,
                metrics.impressions,
                metrics.clicks,
                metrics.cost_micros,
                metrics.conversions,
                metrics.conversions_value,
                metrics.ctr,
                metrics.average_cpc,
                metrics.cost_per_conversion,
                metrics.all_conversions_value,
                metrics.value_per_conversion
            FROM campaign
            WHERE segments.date BETWEEN '{start_date}' AND '{end_date}'
            AND campaign.status = 'ENABLED'
            ORDER BY metrics.cost_micros DESC
        """
        
        response = ga_service.search(customer_id=customer_id, query=query)
        return list(response)
    except Exception as e:
        print(f"Error querying all campaigns: {e}")
        return []

def query_campaign_comparison(client_wrapper, current_start, current_end, prev_start, prev_end):
    """Compare current period vs previous period"""
    try:
        customer_id = client_wrapper.config.customer_id
        ga_service = client_wrapper.client.get_service('GoogleAdsService')
        
        # Current period
        query_current = f"""
            SELECT
                campaign.name,
                campaign.advertising_channel_type,
                campaign.bidding_strategy_type,
                campaign.status,
                metrics.impressions,
                metrics.clicks,
                metrics.cost_micros,
                metrics.conversions,
                metrics.conversions_value,
                metrics.ctr,
                metrics.average_cpc,
                metrics.cost_per_conversion,
                metrics.all_conversions_value
            FROM campaign
            WHERE segments.date BETWEEN '{current_start}' AND '{current_end}'
            AND campaign.status = 'ENABLED'
            ORDER BY metrics.cost_micros DESC
        """
        
        resp_current = ga_service.search(customer_id=customer_id, query=query_current)
        
        # Previous period
        query_prev = f"""
            SELECT
                campaign.name,
                campaign.advertising_channel_type,
                metrics.impressions,
                metrics.clicks,
                metrics.cost_micros,
                metrics.conversions,
                metrics.conversions_value,
                metrics.ctr,
                metrics.average_cpc,
                metrics.cost_per_conversion,
                metrics.all_conversions_value
            FROM campaign
            WHERE segments.date BETWEEN '{prev_start}' AND '{prev_end}'
            AND campaign.status = 'ENABLED'
        """
        
        resp_prev = ga_service.search(customer_id=customer_id, query=query_prev)
        
        return list(resp_current), list(resp_prev)
    except Exception as e:
        print(f"Error in comparison query: {e}")
        return [], []

def main():
    client_wrapper = GoogleAdsClientWrapper()
    
    if not client_wrapper.is_connected():
        print("❌ Google Ads API connection failed")
        return
    
    print("=" * 70)
    print("📊 Chessnut Google Ads 周报分析 - 2026年4月3日")
    print("=" * 70)
    
    # Date ranges
    current_end = '2026-04-02'  # Yesterday (7 days ending yesterday)
    current_start = '2026-03-27'  # 7 days before
    prev_end = '2026-03-26'
    prev_start = '2026-03-20'
    
    # Before/after brand exclusion
    brand_exclusion_start = '2026-03-10'  # Week before exclusion
    brand_exclusion_end = '2026-03-16'
    post_exclusion_start = '2026-03-17'  # Week after exclusion
    post_exclusion_end = '2026-03-23'
    
    print(f"\n📅 当前周期: {current_start} ~ {current_end}")
    print(f"📅 对比周期: {prev_start} ~ {prev_end}")
    print(f"📅 品牌词排除前: {brand_exclusion_start} ~ {brand_exclusion_end}")
    print(f"📅 品牌词排除后: {post_exclusion_start} ~ {post_exclusion_end}")
    
    # ---- 1. Get all enabled campaigns, current period ----
    print("\n" + "=" * 70)
    print("一、所有活跃广告系列概览（近7天）")
    print("=" * 70)
    
    current_rows, prev_rows = query_campaign_comparison(
        client_wrapper, current_start, current_end, prev_start, prev_end
    )
    
    # Aggregate current period by campaign
    current_campaigns = {}
    for row in current_rows:
        name = row.campaign.name
        m = row.metrics
        if name not in current_campaigns:
            current_campaigns[name] = {
                'channel': row.campaign.advertising_channel_type.name if row.campaign.advertising_channel_type else 'UNKNOWN',
                'bidding': row.campaign.bidding_strategy_type.name if row.campaign.bidding_strategy_type else 'UNKNOWN',
                'impressions': 0, 'clicks': 0, 'cost_micros': 0,
                'conversions': 0, 'conv_value': 0, 'all_conv_value': 0,
            }
        c = current_campaigns[name]
        c['impressions'] += m.impressions or 0
        c['clicks'] += m.clicks or 0
        c['cost_micros'] += m.cost_micros or 0
        c['conversions'] += m.conversions or 0
        c['conv_value'] += m.conversions_value or 0
        c['all_conv_value'] += m.all_conversions_value or 0
    
    # Aggregate previous period by campaign
    prev_campaigns = {}
    for row in prev_rows:
        name = row.campaign.name
        m = row.metrics
        if name not in prev_campaigns:
            prev_campaigns[name] = {
                'impressions': 0, 'clicks': 0, 'cost_micros': 0,
                'conversions': 0, 'conv_value': 0, 'all_conv_value': 0,
            }
        c = prev_campaigns[name]
        c['impressions'] += m.impressions or 0
        c['clicks'] += m.clicks or 0
        c['cost_micros'] += m.cost_micros or 0
        c['conversions'] += m.conversions or 0
        c['conv_value'] += m.conversions_value or 0
        c['all_conv_value'] += m.all_conversions_value or 0
    
    # Print campaign table
    print(f"\n{'广告系列':<35} {'类型':<10} {'花费($)':>10} {'ROAS':>8} {'转化':>8} {'CPA($)':>8} {'CTR':>6}")
    print("-" * 95)
    
    total_cost = 0
    total_conv_value = 0
    total_conversions = 0
    
    for name, data in sorted(current_campaigns.items(), key=lambda x: x[1]['cost_micros'], reverse=True):
        cost = data['cost_micros'] / 1_000_000
        conv = data['conversions']
        conv_val = data['all_conv_value']
        roas = conv_val / cost if cost > 0 else 0
        cpa = cost / conv if conv > 0 else 0
        ctr = (data['clicks'] / data['impressions'] * 100) if data['impressions'] > 0 else 0
        
        total_cost += cost
        total_conv_value += conv_val
        total_conversions += conv
        
        ch_type = data['channel'][:8]
        
        # Truncate long names
        display_name = name[:33] if len(name) > 33 else name
        
        print(f"{display_name:<35} {ch_type:<10} ${cost:>8.2f} {roas:>7.1f}x {conv:>7.0f} ${cpa:>7.2f} {ctr:>5.1f}%")
    
    print("-" * 95)
    total_roas = total_conv_value / total_cost if total_cost > 0 else 0
    total_cpa = total_cost / total_conversions if total_conversions > 0 else 0
    print(f"{'合计':<35} {'':10} ${total_cost:>8.2f} {total_roas:>7.1f}x {total_conversions:>7.0f} ${total_cpa:>7.2f}")
    
    # ---- 2. Focus on PMax campaigns ----
    print("\n" + "=" * 70)
    print("二、PMax 广告系列深度分析（品牌词排除影响评估）")
    print("=" * 70)
    
    pmax_targets = ['Performance Max', 'Sales-Performance Max', 'Performance Max-25.2.25']
    
    for target in pmax_targets:
        print(f"\n--- 🎯 {target} ---")
        
        # Current period
        curr_data = current_campaigns.get(target)
        prev_data = prev_campaigns.get(target)
        
        if not curr_data and not prev_data:
            # Try partial match
            matched_curr = {k: v for k, v in current_campaigns.items() if target.lower() in k.lower()}
            matched_prev = {k: v for k, v in prev_campaigns.items() if target.lower() in k.lower()}
            
            if not matched_curr and not matched_prev:
                print(f"  ⚠️ 未找到匹配的广告系列")
                continue
            
            for name, data in matched_curr.items():
                curr_data = data
                prev_data = matched_prev.get(name)
                print(f"  找到: {name}")
        
        if curr_data:
            cost = curr_data['cost_micros'] / 1_000_000
            conv = curr_data['conversions']
            conv_val = curr_data['all_conv_value']
            roas = conv_val / cost if cost > 0 else 0
            cpa = cost / conv if conv > 0 else 0
            ctr = (curr_data['clicks'] / curr_data['impressions'] * 100) if curr_data['impressions'] > 0 else 0
            
            print(f"  当前周期 ({current_start} ~ {current_end}):")
            print(f"    花费: ${cost:,.2f} | 展示: {curr_data['impressions']:,} | 点击: {curr_data['clicks']:,}")
            print(f"    转化: {conv:.0f} | 转化价值: ${conv_val:,.2f}")
            print(f"    ROAS: {roas:.1f}x | CPA: ${cpa:.2f} | CTR: {ctr:.1f}%")
        
        if prev_data:
            p_cost = prev_data['cost_micros'] / 1_000_000
            p_conv = prev_data['conversions']
            p_conv_val = prev_data['all_conv_value']
            p_roas = p_conv_val / p_cost if p_cost > 0 else 0
            p_cpa = p_cost / p_conv if p_conv > 0 else 0
            
            print(f"  上一周期 ({prev_start} ~ {prev_end}):")
            print(f"    花费: ${p_cost:,.2f} | 转化: {p_conv:.0f} | 转化价值: ${p_conv_val:,.2f}")
            print(f"    ROAS: {p_roas:.1f}x | CPA: ${p_cpa:.2f}")
            
            if curr_data:
                cost_chg = ((cost - p_cost) / p_cost * 100) if p_cost > 0 else 0
                roas_chg = ((roas - p_roas) / p_roas * 100) if p_roas > 0 else 0
                cpa_chg = ((cpa - p_cpa) / p_cpa * 100) if p_cpa > 0 else 0
                conv_chg = ((conv - p_conv) / p_conv * 100) if p_conv > 0 else 0
                
                print(f"  📈 变化趋势:")
                print(f"    花费: {cost_chg:+.1f}% | 转化数: {conv_chg:+.1f}%")
                print(f"    ROAS: {roas_chg:+.1f}% | CPA: {cpa_chg:+.1f}%")
                
                status = "✅ 健康" if roas_chg > -15 else ("⚠️ 关注" if roas_chg > -30 else "🔴 警告")
                print(f"    健康状态: {status}")
    
    # ---- 3. Brand exclusion impact (before/after Mar 17) ----
    print("\n" + "=" * 70)
    print("三、品牌词排除前后对比（3/17分界线）")
    print("=" * 70)
    
    # Query brand exclusion period data for PMax campaigns
    ga_service = client_wrapper.client.get_service('GoogleAdsService')
    customer_id = client_wrapper.config.customer_id
    
    for label, s_start, s_end in [
        ("排除前 (3/10-3/16)", brand_exclusion_start, brand_exclusion_end),
        ("排除后 (3/17-3/23)", post_exclusion_start, post_exclusion_end),
    ]:
        print(f"\n  📊 {label}:")
        query = f"""
            SELECT
                campaign.name,
                metrics.impressions,
                metrics.clicks,
                metrics.cost_micros,
                metrics.conversions,
                metrics.conversions_value,
                metrics.all_conversions_value
            FROM campaign
            WHERE segments.date BETWEEN '{s_start}' AND '{s_end}'
            AND campaign.status = 'ENABLED'
            AND campaign.advertising_channel_type = 'PERFORMANCE_MAX'
            ORDER BY metrics.cost_micros DESC
        """
        
        try:
            response = ga_service.search(customer_id=customer_id, query=query)
            pmax_agg = {}
            for row in response:
                name = row.campaign.name
                m = row.metrics
                if name not in pmax_agg:
                    pmax_agg[name] = {'cost_micros': 0, 'conversions': 0, 'conv_value': 0, 'all_conv_value': 0}
                pmax_agg[name]['cost_micros'] += m.cost_micros or 0
                pmax_agg[name]['conversions'] += m.conversions or 0
                pmax_agg[name]['conv_value'] += m.conversions_value or 0
                pmax_agg[name]['all_conv_value'] += m.all_conversions_value or 0
            
            for name, data in pmax_agg.items():
                cost = data['cost_micros'] / 1_000_000
                conv = data['conversions']
                conv_val = data['all_conv_value']
                roas = conv_val / cost if cost > 0 else 0
                print(f"    {name}: 花费 ${cost:,.2f} | 转化 {conv:.0f} | ROAS {roas:.1f}x")
            
            if not pmax_agg:
                print(f"    (无 PMax 广告数据)")
        except Exception as e:
            print(f"    查询错误: {e}")
    
    # ---- 4. Search campaigns performance ----
    print("\n" + "=" * 70)
    print("四、Search 系列广告表现（加大预算后）")
    print("=" * 70)
    
    for name, data in sorted(current_campaigns.items(), key=lambda x: x[1]['cost_micros'], reverse=True):
        if data['channel'] == 'SEARCH':
            cost = data['cost_micros'] / 1_000_000
            conv = data['conversions']
            conv_val = data['all_conv_value']
            roas = conv_val / cost if cost > 0 else 0
            cpa = cost / conv if conv > 0 else 0
            ctr = (data['clicks'] / data['impressions'] * 100) if data['impressions'] > 0 else 0
            
            # Compare with previous
            prev = prev_campaigns.get(name, {})
            if prev:
                p_cost = prev.get('cost_micros', 0) / 1_000_000
                p_conv = prev.get('conversions', 0)
                p_conv_val = prev.get('all_conv_value', 0)
                p_roas = p_conv_val / p_cost if p_cost > 0 else 0
                p_cpa = p_cost / p_conv if p_conv > 0 else 0
                
                cost_chg = ((cost - p_cost) / p_cost * 100) if p_cost > 0 else 0
                roas_chg = ((roas - p_roas) / p_roas * 100) if p_roas > 0 else 0
                
                print(f"\n  📌 {name}")
                print(f"    花费: ${cost:,.2f} (变化: {cost_chg:+.1f}%)")
                print(f"    ROAS: {roas:.1f}x (变化: {roas_chg:+.1f}%) | CPA: ${cpa:.2f}")
                print(f"    转化: {conv:.0f} | 展示: {data['impressions']:,} | CTR: {ctr:.1f}%")
                
                if cost_chg > 20 and roas_chg < -10:
                    print(f"    ⚠️ 预算增加但 ROAS 下降，需关注效率")
                elif cost_chg > 20 and roas_chg >= -5:
                    print(f"    ✅ 预算增加后效率基本持平，可继续放大")
                elif roas_chg > 10:
                    print(f"    🚀 ROAS 提升明显，表现优秀")
            else:
                print(f"\n  📌 {name}")
                print(f"    花费: ${cost:,.2f} | ROAS: {roas:.1f}x | CPA: ${cpa:.2f}")
                print(f"    转化: {conv:.0f} | CTR: {ctr:.1f}%")
    
    # ---- 5. Overall account health summary ----
    print("\n" + "=" * 70)
    print("五、账户整体健康摘要")
    print("=" * 70)
    
    print(f"\n  总花费 (当前7天): ${total_cost:,.2f}")
    print(f"  总转化价值: ${total_conv_value:,.2f}")
    print(f"  整体 ROAS: {total_roas:.1f}x")
    print(f"  总转化数: {total_conversions:.0f}")
    
    # Previous period totals
    prev_total_cost = sum(d['cost_micros'] for d in prev_campaigns.values()) / 1_000_000
    prev_total_conv_val = sum(d['all_conv_value'] for d in prev_campaigns.values())
    prev_total_convs = sum(d['conversions'] for d in prev_campaigns.values())
    prev_roas = prev_total_conv_val / prev_total_cost if prev_total_cost > 0 else 0
    
    print(f"\n  总花费 (上一7天): ${prev_total_cost:,.2f} (变化: {((total_cost - prev_total_cost) / prev_total_cost * 100) if prev_total_cost > 0 else 0:+.1f}%)")
    print(f"  整体 ROAS 变化: {prev_roas:.1f}x → {total_roas:.1f}x")
    
    print("\n" + "=" * 70)
    print("报告完成 | Generated at:", datetime.now().strftime("%Y-%m-%d %H:%M"))
    print("=" * 70)

if __name__ == '__main__':
    main()

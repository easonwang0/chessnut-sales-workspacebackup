"""
Google Ads Skill - 数据分析模块
提供广告表现分析和优化建议功能
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, asdict
from collections import defaultdict

try:
    import pandas as pd
    import matplotlib.pyplot as plt
    HAS_PLOTTING = True
except ImportError:
    HAS_PLOTTING = False
    logging.warning("pandas/matplotlib 未安装，图表功能将受限")

from scripts.google_ads_client import GoogleAdsClientWrapper, CampaignStats
from scripts.config import get_config


@dataclass
class Recommendation:
    """优化建议"""
    priority: str  # high, medium, low
    category: str  # budget, bidding, keywords, creative, audience
    title: str
    message: str
    impact: str
    action: str
    campaign_id: Optional[str] = None
    campaign_name: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class PerformanceAnalyzer:
    """广告表现分析器"""
    
    def __init__(self, client: GoogleAdsClientWrapper, config=None):
        self.client = client
        self.config = config or get_config()
        self.logger = logging.getLogger(__name__)
    
    def analyze_overall_performance(self) -> Dict[str, Any]:
        """分析整体表现"""
        overview = self.client.get_account_overview()
        daily_stats = self.client.get_daily_stats(30)
        
        if not daily_stats:
            return {'error': '无数据可供分析'}
        
        # 计算趋势
        recent_days = daily_stats[-7:]
        previous_days = daily_stats[-14:-7] if len(daily_stats) > 14 else daily_stats[:7]
        
        def calc_avg(daily_data, key):
            if not daily_data:
                return 0
            return sum(d[key] for d in daily_data) / len(daily_data)
        
        recent_avg_ctr = calc_avg(recent_days, 'clicks') / calc_avg(recent_days, 'impressions') * 100 if calc_avg(recent_days, 'impressions') > 0 else 0
        previous_avg_ctr = calc_avg(previous_days, 'clicks') / calc_avg(previous_days, 'impressions') * 100 if calc_avg(previous_days, 'impressions') > 0 else 0
        
        ctr_trend = ((recent_avg_ctr - previous_avg_ctr) / previous_avg_ctr * 100) if previous_avg_ctr > 0 else 0
        
        recent_avg_cpc = calc_avg(recent_days, 'cost') / calc_avg(recent_days, 'clicks') if calc_avg(recent_days, 'clicks') > 0 else 0
        previous_avg_cpc = calc_avg(previous_days, 'cost') / calc_avg(previous_days, 'clicks') if calc_avg(previous_days, 'clicks') > 0 else 0
        
        cpc_trend = ((recent_avg_cpc - previous_avg_cpc) / previous_avg_cpc * 100) if previous_avg_cpc > 0 else 0
        
        return {
            'overview': {
                'impressions': overview.impressions,
                'clicks': overview.clicks,
                'cost': overview.cost,
                'conversions': overview.conversions,
                'ctr': round(overview.ctr, 2),
                'cpc': round(overview.cpc, 2),
            },
            'trends': {
                'ctr_change': round(ctr_trend, 2),
                'cpc_change': round(cpc_trend, 2),
            },
            'daily_data': daily_stats
        }
    
    def analyze_campaigns(self) -> Dict[str, Any]:
        """分析广告系列"""
        campaigns = self.client.get_campaigns()
        
        if not campaigns:
            return {'error': '无广告系列数据'}
        
        # 按花费排序
        sorted_campaigns = sorted(campaigns, key=lambda x: x.cost, reverse=True)
        
        # 分析表现
        analysis = {
            'total_campaigns': len(campaigns),
            'total_cost': sum(c.cost for c in campaigns),
            'total_impressions': sum(c.impressions for c in campaigns),
            'total_clicks': sum(c.clicks for c in campaigns),
            'campaigns': []
        }
        
        for campaign in sorted_campaigns:
            campaign_analysis = {
                'id': campaign.campaign_id,
                'name': campaign.campaign_name,
                'status': campaign.status,
                'cost': round(campaign.cost, 2),
                'impressions': campaign.impressions,
                'clicks': campaign.clicks,
                'ctr': round(campaign.ctr, 2),
                'cpc': round(campaign.cpc, 2),
                'conversions': campaign.conversions,
                'efficiency': self._calculate_efficiency_score(campaign)
            }
            analysis['campaigns'].append(campaign_analysis)
        
        return analysis
    
    def _calculate_efficiency_score(self, campaign: CampaignStats) -> float:
        """计算效率分数 (0-100)"""
        score = 0
        
        # CTR 评分 (最高 40 分)
        if campaign.clicks > 0:
            if campaign.ctr >= 5:
                score += 40
            elif campaign.ctr >= 2:
                score += 30
            elif campaign.ctr >= 1:
                score += 20
            else:
                score += 10
        
        # CPC 评分 (最高 30 分)
        if campaign.cpc > 0:
            if campaign.cpc < 0.5:
                score += 30
            elif campaign.cpc < 1:
                score += 20
            elif campaign.cpc < 2:
                score += 10
        
        # 转化评分 (最高 30 分)
        if campaign.conversions > 0:
            if campaign.cost > 0:
                roas = campaign.conversions * 10 / campaign.cost  # 假设转化价值为 $10
                if roas >= 5:
                    score += 30
                elif roas >= 2:
                    score += 20
                elif roas >= 1:
                    score += 10
        
        return score
    
    def generate_recommendations(self) -> List[Recommendation]:
        """生成优化建议"""
        recommendations = []
        
        try:
            # 获取数据
            overview = self.client.get_account_overview()
            campaigns = self.client.get_campaigns()
            keywords = self.client.get_keyword_performance(100)
            
            thresholds = self.config.get_thresholds()
            
            # 1. CTR 优化建议
            if overview.ctr < thresholds['ctr_min']:
                recommendations.append(Recommendation(
                    priority='high',
                    category='creative',
                    title='点击率过低',
                    message=f'当前 CTR ({overview.ctr:.2f}%) 低于阈值 ({thresholds["ctr_min"]}%)',
                    impact='可能导致广告展示机会浪费和成本上升',
                    action='建议优化广告文案、测试不同的广告变体、检查关键词相关性'
                ))
            
            # 2. CPC 优化建议
            if overview.cpc > thresholds['cpc_max']:
                recommendations.append(Recommendation(
                    priority='high',
                    category='bidding',
                    title='每次点击成本过高',
                    message=f'当前 CPC (${overview.cpc:.2f}) 高于阈值 (${thresholds["cpc_max"]})',
                    impact='广告预算消耗过快，投资回报率可能下降',
                    action='考虑降低出价、优化关键词质量分、扩展长尾关键词'
                ))
            
            # 3. 广告系列效率分析
            for campaign in campaigns:
                if campaign.status == 'ENABLED' and campaign.cost > 0:
                    # 低效广告系列
                    if campaign.ctr < 1 and campaign.cost > 100:
                        recommendations.append(Recommendation(
                            priority='medium',
                            category='campaign',
                            title=f'广告系列 "{campaign.campaign_name}" 效率低',
                            message=f'CTR: {campaign.ctr:.2f}%, CPC: ${campaign.cpc:.2f}',
                            impact='预算可能浪费在低效广告上',
                            action='建议暂停或优化该广告系列，测试新的广告文案和着陆页',
                            campaign_id=campaign.campaign_id,
                            campaign_name=campaign.campaign_name
                        ))
                    
                    # 高花费低转化
                    if campaign.conversions == 0 and campaign.cost > 500:
                        recommendations.append(Recommendation(
                            priority='high',
                            category='campaign',
                            title=f'广告系列 "{campaign.campaign_name}" 无转化',
                            message=f'花费: ${campaign.cost:.2f}, 转化: 0',
                            impact='广告支出未产生任何回报',
                            action='检查着陆页体验、调整受众定位、设置转化跟踪',
                            campaign_id=campaign.campaign_id,
                            campaign_name=campaign.campaign_name
                        ))
            
            # 4. 关键词优化建议
            for keyword in keywords:
                if keyword['clicks'] > 10 and keyword['ctr'] < 1:
                    recommendations.append(Recommendation(
                        priority='medium',
                        category='keywords',
                        title=f'关键词 "{keyword["keyword"][:30]}..." 表现不佳',
                        message=f'点击率: {keyword["ctr"]:.2f}%, 点击次数: {keyword["clicks"]}',
                        impact='可能匹配了不相关的搜索查询',
                        action='考虑添加负面关键词、调整匹配类型或暂停该关键词'
                    ))
            
            # 5. 预算建议
            if overview.cost > 0:
                daily_spend = overview.cost / 30
                if daily_spend > 50:
                    recommendations.append(Recommendation(
                        priority='low',
                        category='budget',
                        title='广告花费较高，建议关注 ROI',
                        message=f'日均花费: ${daily_spend:.2f}',
                        impact='高花费需要更高的转化来保证回报',
                        action='定期审查广告系列表现，确保转化成本在可接受范围内'
                    ))
            
            # 按优先级排序
            priority_order = {'high': 0, 'medium': 1, 'low': 2}
            recommendations.sort(key=lambda x: priority_order.get(x.priority, 3))
            
        except Exception as e:
            self.logger.error(f"生成建议时出错: {e}")
            recommendations.append(Recommendation(
                priority='medium',
                category='system',
                title='数据获取失败',
                message=f'无法完整分析账户数据: {str(e)}',
                impact='分析可能不完整',
                action='请检查 API 连接和配置'
            ))
        
        return recommendations
    
    def generate_report(self, report_type: str = 'daily') -> Dict[str, Any]:
        """生成报告"""
        if report_type == 'daily':
            return self._generate_daily_report()
        elif report_type == 'weekly':
            return self._generate_weekly_report()
        elif report_type == 'monthly':
            return self._generate_monthly_report()
        else:
            return self._generate_daily_report()
    
    def _generate_daily_report(self) -> Dict[str, Any]:
        """生成日报"""
        overview = self.client.get_account_overview()
        daily_stats = self.client.get_daily_stats(1)
        
        return {
            'report_type': 'daily',
            'generated_at': datetime.now().isoformat(),
            'account': {
                'id': overview.customer_id,
                'name': overview.customer_descriptive_name
            },
            'summary': {
                'impressions': overview.impressions,
                'clicks': overview.clicks,
                'cost': round(overview.cost, 2),
                'ctr': round(overview.ctr, 2),
                'cpc': round(overview.cpc, 2)
            },
            'recommendations': [r.to_dict() for r in self.generate_recommendations()]
        }
    
    def _generate_weekly_report(self) -> Dict[str, Any]:
        """生成周报"""
        overview = self.client.get_account_overview()
        campaigns = self.client.get_campaigns()
        daily_stats = self.client.get_daily_stats(7)
        
        # 计算周趋势
        if len(daily_stats) >= 7:
            first_half = daily_stats[:3]
            second_half = daily_stats[-4:]
            
            first_half_cost = sum(d['cost'] for d in first_half)
            second_half_cost = sum(d['cost'] for d in second_half)
            
            cost_change = ((second_half_cost - first_half_cost) / first_half_cost * 100) if first_half_cost > 0 else 0
        else:
            cost_change = 0
        
        return {
            'report_type': 'weekly',
            'generated_at': datetime.now().isoformat(),
            'period': '过去 7 天',
            'account': {
                'id': overview.customer_id,
                'name': overview.customer_descriptive_name
            },
            'summary': {
                'impressions': overview.impressions,
                'clicks': overview.clicks,
                'cost': round(overview.cost, 2),
                'ctr': round(overview.ctr, 2),
                'cpc': round(overview.cpc, 2),
                'cost_change_pct': round(cost_change, 2)
            },
            'top_campaigns': [
                {
                    'name': c.campaign_name,
                    'cost': round(c.cost, 2),
                    'ctr': round(c.ctr, 2)
                }
                for c in sorted(campaigns, key=lambda x: x.cost, reverse=True)[:5]
            ],
            'recommendations': [r.to_dict() for r in self.generate_recommendations()]
        }
    
    def _generate_monthly_report(self) -> Dict[str, Any]:
        """生成月报"""
        overview = self.client.get_account_overview()
        campaigns = self.client.get_campaigns()
        daily_stats = self.client.get_daily_stats(30)
        analysis = self.analyze_campaigns()
        
        return {
            'report_type': 'monthly',
            'generated_at': datetime.now().isoformat(),
            'period': '过去 30 天',
            'account': {
                'id': overview.customer_id,
                'name': overview.customer_descriptive_name
            },
            'summary': overview.__dict__,
            'campaign_performance': analysis,
            'recommendations': [r.to_dict() for r in self.generate_recommendations()]
        }
    
    def detect_anomalies(self) -> List[Dict[str, Any]]:
        """检测异常"""
        anomalies = []
        thresholds = self.config.get_thresholds()
        
        try:
            overview = self.client.get_account_overview()
            campaigns = self.client.get_campaigns()
            
            # 检查 CTR 异常
            if overview.ctr < thresholds['ctr_min']:
                anomalies.append({
                    'type': 'ctr_low',
                    'severity': 'warning',
                    'metric': 'CTR',
                    'current': round(overview.ctr, 2),
                    'threshold': thresholds['ctr_min'],
                    'message': f'CTR 低于正常水平'
                })
            
            # 检查 CPC 异常
            if overview.cpc > thresholds['cpc_max']:
                anomalies.append({
                    'type': 'cpc_high',
                    'severity': 'warning',
                    'metric': 'CPC',
                    'current': round(overview.cpc, 2),
                    'threshold': thresholds['cpc_max'],
                    'message': f'CPC 过高'
                })
            
            # 检查广告系列异常
            for campaign in campaigns:
                if campaign.status == 'ENABLED':
                    if campaign.cost > 100 and campaign.ctr < 0.5:
                        anomalies.append({
                            'type': 'campaign_inefficient',
                            'severity': 'warning',
                            'metric': 'Campaign CTR',
                            'current': round(campaign.ctr, 2),
                            'threshold': 0.5,
                            'campaign': campaign.campaign_name,
                            'message': f'广告系列 "{campaign.campaign_name}" 效率低'
                        })
            
        except Exception as e:
            self.logger.error(f"检测异常时出错: {e}")
        
        return anomalies


def analyze_performance(client: GoogleAdsClientWrapper, config=None) -> PerformanceAnalyzer:
    """创建分析器实例"""
    return PerformanceAnalyzer(client, config)


def get_recommendations(client: GoogleAdsClientWrapper, config=None) -> List[Recommendation]:
    """获取优化建议"""
    analyzer = PerformanceAnalyzer(client, config)
    return analyzer.generate_recommendations()
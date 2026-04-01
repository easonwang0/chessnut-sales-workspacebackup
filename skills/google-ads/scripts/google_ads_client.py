"""
Google Ads Skill - Google Ads API 客户端模块
封装 Google Ads API 的核心功能
"""

import os
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from dataclasses import dataclass

try:
    from google.ads.googleads.client import GoogleAdsClient
    from google.ads.googleads.errors import GoogleAdsException
except ImportError:
    logging.warning("google-ads-python 未安装，某些功能将受限")

from scripts.config import get_config


@dataclass
class AccountStats:
    """账户统计信息"""
    customer_id: str
    customer_descriptive_name: str
    impressions: int
    clicks: int
    cost_micros: float
    conversions: float
    ctr: float  # 点击率
    cpc: float  # 每次点击成本
    cost_per_conversion: float
    
    @property
    def cost(self) -> float:
        """返回美元成本"""
        return self.cost_micros / 1_000_000


@dataclass
class CampaignStats:
    """广告系列统计信息"""
    campaign_id: str
    campaign_name: str
    status: str
    impressions: int
    clicks: int
    cost_micros: float
    conversions: float
    ctr: float
    cpc: float
    cost_per_conversion: float
    
    @property
    def cost(self) -> float:
        return self.cost_micros / 1_000_000


class GoogleAdsClientWrapper:
    """Google Ads API 客户端封装"""
    
    def __init__(self, config=None):
        self.config = config or get_config()
        self.client = None
        self.logger = logging.getLogger(__name__)
        self._setup_logging()
        self._init_client()
    
    def _setup_logging(self):
        """设置日志"""
        log_level = getattr(logging, self.config.log_level.upper(), logging.INFO)
        logging.basicConfig(level=log_level)
        self.logger.setLevel(log_level)
    
    def _init_client(self):
        """初始化 Google Ads 客户端"""
        try:
            credentials = {
                'developer_token': self.config.developer_token,
                'refresh_token': self.config.refresh_token,
                'client_id': self.config.client_id,
                'client_secret': self.config.client_secret,
                'login_customer_id': self.config.login_customer_id,
                'use_proto_plus': True
            }
            
            # 移除空值
            credentials = {k: v for k, v in credentials.items() if v}
            
            if len(credentials) >= 4:
                self.client = GoogleAdsClient.load_from_dict(credentials)
                self.logger.info("Google Ads 客户端初始化成功")
            else:
                self.logger.warning("凭证不完整，请检查配置文件")
                
        except Exception as e:
            self.logger.error(f"初始化 Google Ads 客户端失败: {e}")
    
    def _format_date(self, date_obj: datetime) -> str:
        """格式化日期为 YYYY-MM-DD"""
        return date_obj.strftime('%Y-%m-%d')
    
    def _get_date_range(self, period: str = '30d') -> tuple:
        """获取日期范围"""
        end_date = datetime.now()
        period_map = {
            '7d': 7,
            '14d': 14,
            '30d': 30,
            '90d': 90,
            'yesterday': 1,
            'last_7d': 7,
            'last_30d': 30,
        }
        
        days = period_map.get(period, 30)
        start_date = end_date - timedelta(days=days)
        
        return self._format_date(start_date), self._format_date(end_date)
    
    def get_account_overview(self) -> AccountStats:
        """获取账户概览"""
        try:
            customer_id = self.config.customer_id
            ga_service = self.client.get_service('GoogleAdsService')
            
            start_date, end_date = self._get_date_range(self.config.default_period)
            
            query = f"""
                SELECT
                    customer.id,
                    customer.descriptive_name,
                    metrics.impressions,
                    metrics.clicks,
                    metrics.cost_micros,
                    metrics.conversions,
                    metrics.ctr,
                    metrics.average_cpc,
                    metrics.cost_per_conversion
                FROM customer
                WHERE segments.date BETWEEN '{start_date}' AND '{end_date}'
            """
            
            response = ga_service.search(customer_id=customer_id, query=query)
            
            for row in response:
                customer = row.customer
                metrics = row.metrics
                
                return AccountStats(
                    customer_id=str(customer.id),
                    customer_descriptive_name=customer.descriptive_name or 'Unknown',
                    impressions=metrics.impressions or 0,
                    clicks=metrics.clicks or 0,
                    cost_micros=metrics.cost_micros or 0,
                    conversions=metrics.conversions or 0,
                    ctr=(metrics.ctr or 0) * 100,  # 转换为百分比
                    cpc=(metrics.average_cpc or 0) / 1_000_000,
                    cost_per_conversion=(metrics.cost_per_conversion or 0) / 1_000_000
                )
            
            return None
            
        except GoogleAdsException as e:
            self.logger.error(f"API 错误: {e}")
            raise
        except Exception as e:
            self.logger.error(f"获取账户概览失败: {e}")
            raise
    
    def get_campaigns(self, status_filter: Optional[str] = None) -> List[CampaignStats]:
        """获取广告系列列表"""
        try:
            customer_id = self.config.customer_id
            ga_service = self.client.get_service('GoogleAdsService')
            
            start_date, end_date = self._get_date_range(self.config.default_period)
            
            status_condition = ""
            if status_filter:
                status_condition = f"AND campaign.status = '{status_filter.upper()}'"
            
            query = f"""
                SELECT
                    campaign.id,
                    campaign.name,
                    campaign.status,
                    metrics.impressions,
                    metrics.clicks,
                    metrics.cost_micros,
                    metrics.conversions,
                    metrics.ctr,
                    metrics.average_cpc,
                    metrics.cost_per_conversion
                FROM campaign
                WHERE segments.date BETWEEN '{start_date}' AND '{end_date}'
                {status_condition}
                ORDER BY metrics.cost_micros DESC
            """
            
            response = ga_service.search(customer_id=customer_id, query=query)
            
            campaigns = []
            for row in response:
                campaign = row.campaign
                metrics = row.metrics
                
                campaigns.append(CampaignStats(
                    campaign_id=str(campaign.id),
                    campaign_name=campaign.name,
                    status=campaign.status.name,
                    impressions=metrics.impressions or 0,
                    clicks=metrics.clicks or 0,
                    cost_micros=metrics.cost_micros or 0,
                    conversions=metrics.conversions or 0,
                    ctr=(metrics.ctr or 0) * 100,
                    cpc=(metrics.average_cpc or 0) / 1_000_000,
                    cost_per_conversion=(metrics.cost_per_conversion or 0) / 1_000_000
                ))
            
            return campaigns
            
        except GoogleAdsException as e:
            self.logger.error(f"API 错误: {e}")
            raise
        except Exception as e:
            self.logger.error(f"获取广告系列失败: {e}")
            raise
    
    def get_daily_stats(self, days: int = 7) -> List[Dict[str, Any]]:
        """获取每日统计数据"""
        try:
            customer_id = self.config.customer_id
            ga_service = self.client.get_service('GoogleAdsService')
            
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            query = f"""
                SELECT
                    segments.date,
                    metrics.impressions,
                    metrics.clicks,
                    metrics.cost_micros,
                    metrics.conversions,
                    metrics.ctr,
                    metrics.average_cpc
                FROM campaign
                WHERE segments.date BETWEEN '{self._format_date(start_date)}' AND '{self._format_date(end_date)}'
                ORDER BY segments.date ASC
            """
            
            response = ga_service.search(customer_id=customer_id, query=query)
            
            daily_stats = {}
            for row in response:
                date = str(row.segments.date)
                metrics = row.metrics
                
                if date not in daily_stats:
                    daily_stats[date] = {
                        'date': date,
                        'impressions': 0,
                        'clicks': 0,
                        'cost': 0,
                        'conversions': 0,
                    }
                
                daily_stats[date]['impressions'] += metrics.impressions or 0
                daily_stats[date]['clicks'] += metrics.clicks or 0
                daily_stats[date]['cost'] += (metrics.cost_micros or 0) / 1_000_000
                daily_stats[date]['conversions'] += metrics.conversions or 0
            
            return list(daily_stats.values())
            
        except GoogleAdsException as e:
            self.logger.error(f"API 错误: {e}")
            raise
        except Exception as e:
            self.logger.error(f"获取每日统计失败: {e}")
            raise
    
    def get_keyword_performance(self, limit: int = 50) -> List[Dict[str, Any]]:
        """获取关键词表现"""
        try:
            customer_id = self.config.customer_id
            ga_service = self.client.get_service('GoogleAdsService')
            
            start_date, end_date = self._get_date_range(self.config.default_period)
            
            query = f"""
                SELECT
                    keyword_view.resource_name,
                    ad_group_criterion.keyword.text,
                    metrics.impressions,
                    metrics.clicks,
                    metrics.cost_micros,
                    metrics.conversions,
                    metrics.ctr,
                    metrics.average_cpc
                FROM keyword_view
                WHERE segments.date BETWEEN '{start_date}' AND '{end_date}'
                ORDER BY metrics.clicks DESC
                LIMIT {limit}
            """
            
            response = ga_service.search(customer_id=customer_id, query=query)
            
            keywords = []
            for row in response:
                keywords.append({
                    'keyword': row.ad_group_criterion.keyword.text if hasattr(row, 'ad_group_criterion') else 'Unknown',
                    'impressions': row.metrics.impressions or 0,
                    'clicks': row.metrics.clicks or 0,
                    'cost': (row.metrics.cost_micros or 0) / 1_000_000,
                    'conversions': row.metrics.conversions or 0,
                    'ctr': (row.metrics.ctr or 0) * 100,
                    'cpc': (row.metrics.average_cpc or 0) / 1_000_000,
                })
            
            return keywords
            
        except GoogleAdsException as e:
            self.logger.error(f"API 错误: {e}")
            raise
        except Exception as e:
            self.logger.error(f"获取关键词表现失败: {e}")
            raise
    
    def get_account_health(self) -> Dict[str, Any]:
        """获取账户健康状态"""
        try:
            overview = self.get_account_overview()
            campaigns = self.get_campaigns()
            
            active_campaigns = [c for c in campaigns if c.status == 'ENABLED']
            paused_campaigns = [c for c in campaigns if c.status == 'PAUSED']
            
            return {
                'status': 'healthy',
                'account_id': overview.customer_id,
                'account_name': overview.customer_descriptive_name,
                'total_campaigns': len(campaigns),
                'active_campaigns': len(active_campaigns),
                'paused_campaigns': len(paused_campaigns),
                'total_impressions': overview.impressions,
                'total_clicks': overview.clicks,
                'total_cost': overview.cost,
                'overall_ctr': overview.ctr,
                'overall_cpc': overview.cpc,
                'conversions': overview.conversions,
            }
            
        except Exception as e:
            self.logger.error(f"获取账户健康状态失败: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def is_connected(self) -> bool:
        """检查是否已连接"""
        return self.client is not None


def create_client(config_path: Optional[str] = None) -> GoogleAdsClientWrapper:
    """创建 Google Ads 客户端"""
    return GoogleAdsClientWrapper(config_path)
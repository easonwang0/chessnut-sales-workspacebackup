"""
Google Ads Skill - 配置文件加载模块
"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, Optional


class Config:
    """配置管理器"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or self._find_config_file()
        self.config: Dict[str, Any] = {}
        self._load_config()
    
    def _find_config_file(self) -> str:
        """查找配置文件"""
        # 优先级：环境变量 > 用户目录 > 当前目录
        env_path = os.environ.get('GOOGLE_ADS_CONFIG_PATH')
        if env_path and os.path.exists(env_path):
            return env_path
        
        user_config = Path.home() / '.google-ads-config.yaml'
        if user_config.exists():
            return str(user_config)
        
        current_dir = Path.cwd() / 'google-ads-config.yaml'
        if current_dir.exists():
            return str(current_dir)
        
        # 返回默认路径（即使不存在，也会创建空配置）
        return str(user_config)
    
    def _load_config(self):
        """加载配置文件"""
        config_file = Path(self.config_path)
        
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f) or {}
        else:
            self.config = {}
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值，支持点号分隔的路径"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
            
            if value is None:
                return default
        
        # 检查环境变量覆盖
        env_key = f"GOOGLE_ADS_{key.upper().replace('.', '_')}"
        env_value = os.environ.get(env_key)
        if env_value is not None:
            return env_value
        
        return value
    
    @property
    def client_id(self) -> str:
        return self.get('google_ads.client_id', '')
    
    @property
    def client_secret(self) -> str:
        return self.get('google_ads.client_secret', '')
    
    @property
    def refresh_token(self) -> str:
        return self.get('google_ads.refresh_token', '')
    
    @property
    def developer_token(self) -> str:
        return self.get('google_ads.developer_token', '')
    
    @property
    def login_customer_id(self) -> str:
        return self.get('google_ads.login_customer_id', '')
    
    @property
    def customer_id(self) -> str:
        return self.get('google_ads.customer_id', '') or self.login_customer_id
    
    @property
    def default_period(self) -> str:
        return self.get('reporting.default_period', '30d')
    
    @property
    def monitoring_enabled(self) -> bool:
        return self.get('monitoring.enabled', False)
    
    @property
    def monitoring_interval(self) -> int:
        return self.get('monitoring.interval', 60)
    
    @property
    def notifications_enabled(self) -> bool:
        return self.get('notifications.enabled', False)
    
    @property
    def log_level(self) -> str:
        return self.get('logging.level', 'INFO')
    
    def get_thresholds(self) -> Dict[str, float]:
        """获取异常检测阈值"""
        return self.get('monitoring.thresholds', {
            'ctr_min': 0.5,
            'cpc_max': 10.0,
            'spend_max': 1000.0,
            'roas_min': 1.0
        })
    
    def get_slack_config(self) -> Optional[Dict]:
        """获取 Slack 配置"""
        return self.get('notifications.channels.slack')
    
    def get_email_config(self) -> Optional[Dict]:
        """获取邮件配置"""
        return self.get('notifications.channels.email')


def get_config(config_path: Optional[str] = None) -> Config:
    """获取配置实例"""
    return Config(config_path)
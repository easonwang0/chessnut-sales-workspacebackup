"""
Google Ads Skill - 工具函数模块
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from pathlib import Path


def format_currency(amount: float, currency: str = 'USD') -> str:
    """格式化货币"""
    return f"{currency} {amount:,.2f}"


def format_number(num: int) -> str:
    """格式化数字"""
    if num >= 1_000_000:
        return f"{num / 1_000_000:.1f}M"
    elif num >= 1_000:
        return f"{num / 1_000:.1f}K"
    else:
        return str(num)


def format_percentage(value: float, decimals: int = 2) -> str:
    """格式化百分比"""
    return f"{value:.{decimals}f}%"


def parse_date_range(period: str) -> tuple:
    """解析日期范围"""
    now = datetime.now()
    period_map = {
        'today': (now, now),
        'yesterday': (now - timedelta(days=1), now - timedelta(days=1)),
        '7d': (now - timedelta(days=7), now),
        '14d': (now - timedelta(days=14), now),
        '30d': (now - timedelta(days=30), now),
        '90d': (now - timedelta(days=90), now),
        'last_7d': (now - timedelta(days=14), now - timedelta(days=7)),
        'last_30d': (now - timedelta(days=60), now - timedelta(days=30)),
    }
    
    if period in period_map:
        return period_map[period]
    
    return (now - timedelta(days=30), now)


def calculate_trend(current: float, previous: float) -> Dict[str, float]:
    """计算趋势"""
    if previous == 0:
        return {'change': 0, 'direction': 'stable'}
    
    change = ((current - previous) / previous) * 100
    
    if change > 1:
        direction = 'up'
    elif change < -1:
        direction = 'down'
    else:
        direction = 'stable'
    
    return {
        'change': round(change, 2),
        'direction': direction
    }


def safe_divide(a: float, b: float, default: float = 0) -> float:
    """安全除法"""
    try:
        return a / b if b != 0 else default
    except (TypeError, ZeroDivisionError):
        return default


def save_json(data: Any, filepath: str, indent: int = 2):
    """保存 JSON 文件"""
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=indent, ensure_ascii=False)


def load_json(filepath: str) -> Any:
    """加载 JSON 文件"""
    path = Path(filepath)
    
    if not path.exists():
        return None
    
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


class Logger:
    """日志记录器"""
    
    def __init__(self, name: str = 'google-ads', log_file: Optional[str] = None):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(
            logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        )
        self.logger.addHandler(console_handler)
        
        # 文件处理器
        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(
                logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            )
            self.logger.addHandler(file_handler)
    
    def info(self, message: str):
        self.logger.info(message)
    
    def warning(self, message: str):
        self.logger.warning(message)
    
    def error(self, message: str):
        self.logger.error(message)
    
    def debug(self, message: str):
        self.logger.debug(message)


def get_logger(name: str = 'google-ads', log_file: Optional[str] = None) -> Logger:
    """获取日志记录器"""
    return Logger(name, log_file)
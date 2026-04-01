"""
Google Ads Skill - 通知模块
提供多种渠道的通知功能
"""

import json
import logging
import smtplib
import threading
import time
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Any, Dict, List, Optional, Callable
from dataclasses import dataclass

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

from scripts.config import get_config


@dataclass
class Notification:
    """通知对象"""
    title: str
    message: str
    level: str = 'info'  # info, warning, error, critical
    channel: str = 'console'
    data: Optional[Dict] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'title': self.title,
            'message': self.message,
            'level': self.level,
            'channel': self.channel,
            'data': self.data,
            'timestamp': datetime.now().isoformat()
        }


class Notifier:
    """通知器基类"""
    
    def send(self, notification: Notification) -> bool:
        """发送通知"""
        raise NotImplementedError


class ConsoleNotifier(Notifier):
    """控制台通知器"""
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        self.logger = logger or logging.getLogger(__name__)
    
    def send(self, notification: Notification) -> bool:
        """输出到控制台"""
        level_method = getattr(self.logger, notification.level, self.logger.info)
        level_method(f"[{notification.channel.upper()}] {notification.title}: {notification.message}")
        return True


class SlackNotifier(Notifier):
    """Slack 通知器"""
    
    def __init__(self, webhook_url: str, channel: str = '#ads-alerts'):
        self.webhook_url = webhook_url
        self.channel = channel
        self.logger = logging.getLogger(__name__)
    
    def send(self, notification: Notification) -> bool:
        """发送 Slack 消息"""
        if not HAS_REQUESTS:
            self.logger.warning("requests 库未安装，无法发送 Slack 通知")
            return False
        
        try:
            payload = {
                'channel': self.channel,
                'username': 'Google Ads Monitor',
                'icon_emoji': ':chart_with_upwards_trend:',
                'attachments': [{
                    'color': self._get_color(notification.level),
                    'title': notification.title,
                    'text': notification.message,
                    'fields': self._format_fields(notification.data),
                    'footer': 'Google Ads Monitor',
                    'ts': int(datetime.now().timestamp())
                }]
            }
            
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            return response.status_code == 200
            
        except Exception as e:
            self.logger.error(f"发送 Slack 通知失败: {e}")
            return False
    
    def _get_color(self, level: str) -> str:
        """获取颜色"""
        colors = {
            'info': '#36a64f',
            'warning': '#ffcc00',
            'error': '#ff0000',
            'critical': '#8b0000'
        }
        return colors.get(level, '#36a64f')
    
    def _format_fields(self, data: Optional[Dict]) -> List[Dict]:
        """格式化字段"""
        if not data:
            return []
        
        fields = []
        for key, value in data.items():
            fields.append({
                'title': key.replace('_', ' ').title(),
                'value': str(value),
                'short': True
            })
        return fields


class EmailNotifier(Notifier):
    """邮件通知器"""
    
    def __init__(self, smtp_config: Dict):
        self.smtp_host = smtp_config.get('smtp_host', 'smtp.gmail.com')
        self.smtp_port = smtp_config.get('smtp_port', 587)
        self.smtp_user = smtp_config.get('smtp_user')
        self.smtp_password = smtp_config.get('smtp_password')
        self.recipients = smtp_config.get('recipients', [])
        self.logger = logging.getLogger(__name__)
    
    def send(self, notification: Notification) -> bool:
        """发送邮件"""
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"[Google Ads] {notification.title}"
            msg['From'] = self.smtp_user
            msg['To'] = ', '.join(self.recipients)
            
            html_content = self._create_html_content(notification)
            msg.attach(MIMEText(html_content, 'html'))
            
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            return True
            
        except Exception as e:
            self.logger.error(f"发送邮件通知失败: {e}")
            return False
    
    def _create_html_content(self, notification: Notification) -> str:
        """创建 HTML 内容"""
        color = {
            'info': '#4CAF50',
            'warning': '#FF9800',
            'error': '#F44336',
            'critical': '#B71C1C'
        }.get(notification.level, '#4CAF50')
        
        return f"""
        <html>
        <body>
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <h2 style="color: {color};">{notification.title}</h2>
                <p>{notification.message}</p>
                <hr>
                <p style="color: #666; font-size: 12px;">
                    来自 Google Ads Monitor<br>
                    {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                </p>
            </div>
        </body>
        </html>
        """


class NotificationManager:
    """通知管理器"""
    
    def __init__(self, config=None):
        self.config = config or get_config()
        self.notifiers: List[Notifier] = []
        self.logger = logging.getLogger(__name__)
        self._init_notifiers()
    
    def _init_notifiers(self):
        """初始化通知器"""
        # 控制台通知
        self.notifiers.append(ConsoleNotifier(self.logger))
        
        # Slack 通知
        slack_config = self.config.get_slack_config()
        if slack_config and slack_config.get('webhook_url'):
            self.notifiers.append(SlackNotifier(
                webhook_url=slack_config['webhook_url'],
                channel=slack_config.get('channel', '#ads-alerts')
            ))
        
        # 邮件通知
        email_config = self.config.get_email_config()
        if email_config and email_config.get('smtp_user'):
            self.notifiers.append(EmailNotifier(email_config))
    
    def notify(self, title: str, message: str, level: str = 'info', 
               channel: str = 'all', data: Optional[Dict] = None):
        """发送通知"""
        notification = Notification(
            title=title,
            message=message,
            level=level,
            channel=channel,
            data=data
        )
        
        if channel == 'all':
            for notifier in self.notifiers:
                notifier.send(notification)
        else:
            for notifier in self.notifiers:
                if hasattr(notifier, 'channel') and notifier.channel == channel:
                    notifier.send(notification)
                    break
    
    def info(self, title: str, message: str, **kwargs):
        """发送信息通知"""
        self.notify(title, message, level='info', **kwargs)
    
    def warning(self, title: str, message: str, **kwargs):
        """发送警告通知"""
        self.notify(title, message, level='warning', **kwargs)
    
    def error(self, title: str, message: str, **kwargs):
        """发送错误通知"""
        self.notify(title, message, level='error', **kwargs)
    
    def critical(self, title: str, message: str, **kwargs):
        """发送严重通知"""
        self.notify(title, message, level='critical', **kwargs)


class AdsMonitor:
    """广告监控器"""
    
    def __init__(self, interval: int = 60, alert_channels: List[str] = None, 
                 config=None):
        self.config = config or get_config()
        self.interval = interval
        self.alert_channels = alert_channels or ['console']
        self.notifier = NotificationManager(self.config)
        self.running = False
        self.check_callback: Optional[Callable] = None
        self.logger = logging.getLogger(__name__)
    
    def set_check_callback(self, callback: Callable):
        """设置检查回调函数"""
        self.check_callback = callback
    
    def start(self):
        """启动监控"""
        self.running = True
        self.logger.info(f"启动广告监控，间隔: {self.interval} 分钟")
        
        while self.running:
            try:
                self._run_check()
            except Exception as e:
                self.logger.error(f"监控检查失败: {e}")
            
            time.sleep(self.interval * 60)
    
    def stop(self):
        """停止监控"""
        self.running = False
        self.logger.info("停止广告监控")
    
    def _run_check(self):
        """执行检查"""
        if self.check_callback:
            result = self.check_callback()
            self._handle_result(result)
        else:
            self.logger.warning("未设置检查回调函数")
    
    def _handle_result(self, result: Dict[str, Any]):
        """处理检查结果"""
        if not result:
            return
        
        # 检查异常
        anomalies = result.get('anomalies', [])
        if anomalies:
            for anomaly in anomalies:
                self.notifier.warning(
                    title=anomaly.get('message', '检测到异常'),
                    message=f"指标: {anomaly.get('metric')}, 当前值: {anomaly.get('current')}",
                    data=anomaly,
                    channel='all'
                )
        
        # 发送状态摘要
        summary = result.get('summary', {})
        if summary:
            self.notifier.info(
                title="广告账户状态报告",
                message=f"展示: {summary.get('impressions', 0)}, "
                        f"点击: {summary.get('clicks', 0)}, "
                        f"花费: ${summary.get('cost', 0):.2f}",
                data=summary
            )


def create_notification_manager(config=None) -> NotificationManager:
    """创建通知管理器"""
    return NotificationManager(config)


def create_monitor(interval: int = 60, alert_channels: List[str] = None, 
                   config=None) -> AdsMonitor:
    """创建监控器"""
    return AdsMonitor(interval, alert_channels, config)
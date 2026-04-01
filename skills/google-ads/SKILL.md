---
name: google-ads
description: Google Ads 账户管理 Skill，提供广告数据读取、表现分析和优化建议功能。支持定时检查和主动提醒。
---

# Google Ads Management

## Overview

这个 Skill 允许你管理和分析 Google Ads 广告账户，提供以下核心功能：

1. **数据读取** - 获取展示次数、点击次数、花费、CPC 等关键指标
2. **表现分析** - 分析广告系列和广告组的表现数据
3. **优化建议** - 基于数据提供智能优化建议
4. **定时检查** - 支持自动定时检查广告表现
5. **主动提醒** - 当关键指标异常时主动通知

## Quick Start

### 前提条件
- Google Ads API 凭证（OAuth 2.0 或服务账号）
- Python 3.8+
- 必要的 Python 库

### 安装依赖
```bash
pip install google-ads pandas matplotlib
```

### 配置认证
1. 按照 `references/setup_guide.md` 获取 API 凭证
2. 将凭证文件保存到安全位置
3. 设置环境变量或配置文件

### 基本使用
```bash
# 查看账户概览
python scripts/main.py overview

# 分析广告表现
python scripts/main.py analyze

# 运行完整检查
python scripts/main.py check

# 定时检查模式
python scripts/main.py monitor --interval 60
```

## Core Capabilities

### 1. 数据读取 (Data Fetching)
从 Google Ads API 获取以下数据：
- 账户级别统计
- 广告系列（Campaign）性能
- 广告组（Ad Group）表现
- 关键词效果
- 广告创意指标

**命令：** `python scripts/main.py fetch [--level account|campaign|adgroup]`

### 2. 表现分析 (Performance Analysis)
分析关键绩效指标：
- CTR（点击率）趋势
- CPC（每次点击成本）
- ROAS（广告支出回报率）
- 展示份额
- 转化率

**命令：** `python scripts/main.py analyze [--period 7d|30d|90d]`

### 3. 优化建议 (Optimization Recommendations)
基于分析结果提供建议：
- 预算优化建议
- 出价策略调整
- 关键词优化
- 广告创意改进
- 受众群体优化

**命令：** `python scripts/main.py recommend`

### 4. 定时监控 (Scheduled Monitoring)
设置自动检查机制：
- 可配置检查间隔
- 异常指标警报
- 趋势变化通知

**命令：** `python scripts/main.py monitor [--interval minutes] [--alert]`

## Task Categories

### 日常监控
- **检查账户健康状态**：`python scripts/main.py health`
- **查看今日表现**：`python scripts/main.py today`
- **对比昨日数据**：`python scripts/main.py compare --period yesterday`

### 深度分析
- **广告系列排名**：`python scripts/main.py ranking --metric ctr`
- **关键词机会发现**：`python scripts/main.py opportunities`
- **预算效率分析**：`python scripts/main.py budget-analysis`

### 报告生成
- **生成日报**：`python scripts/main.py report --type daily`
- **生成周报**：`python scripts/main.py report --type weekly`
- **导出数据**：`python scripts/main.py export --format csv`

## Workflows

### 完整分析流程
1. **获取数据** → `python scripts/main.py fetch --level account`
2. **分析表现** → `python scripts/main.py analyze --period 30d`
3. **获取建议** → `python scripts/main.py recommend`
4. **生成报告** → `python scripts/main.py report --type weekly`

### 异常检测流程
1. **启动监控** → `python scripts/main.py monitor --interval 30 --alert`
2. **接收警报** → 系统自动通知异常
3. **问题诊断** → `python scripts/main.py diagnose --issue [问题描述]`
4. **应用修复** → 参考建议调整出价/预算

## Resources

### scripts/
- `google_ads_client.py` - Google Ads API 客户端封装
- `analyzer.py` - 数据分析和报告生成
- `notifier.py` - 通知和提醒功能
- `main.py` - 主入口脚本
- `config.py` - 配置文件
- `utils.py` - 工具函数

### references/
- `setup_guide.md` - 设置和配置指南
- `api_guide.md` - Google Ads API 使用说明
- `metrics_glossary.md` - 指标术语表

### assets/
- `templates/` - 报告模板
- `config_template.yaml` - 配置文件模板

## Configuration

### 环境变量
```bash
export GOOGLE_ADS_CLIENT_ID="your-client-id"
export GOOGLE_ADS_CLIENT_SECRET="your-client-secret"
export GOOGLE_ADS_REFRESH_TOKEN="your-refresh-token"
export GOOGLE_ADS_DEVELOPER_TOKEN="your-developer-token"
export GOOGLE_ADS_LOGIN_CUSTOMER_ID="your-customer-id"
```

### 配置文件
使用 `assets/config_template.yaml` 创建 `~/.google-ads-config.yaml`：
```yaml
google_ads:
  client_id: "your-client-id"
  client_secret: "your-client-secret"
  refresh_token: "your-refresh-token"
  developer_token: "your-developer-token"
  login_customer_id: "your-customer-id"
  logging:
    file: "google-ads.log"
    level: "INFO"
```

## Examples

### 示例 1: 获取账户概览
```bash
python scripts/main.py overview
# 输出：展示次数、点击次数、花费、CPC、CTR 等核心指标
```

### 示例 2: 分析最近 7 天表现
```bash
python scripts/main.py analyze --period 7d
# 输出：每日趋势图表 + 关键指标分析
```

### 示例 3: 获取优化建议
```python
from scripts.analyzer import get_recommendations

recommendations = get_recommendations(customer_id="1234567890")
for rec in recommendations:
    print(f"优先级: {rec.priority}")
    print(f"建议: {rec.message}")
    print(f"预期影响: {rec.impact}")
```

### 示例 4: 设置监控
```python
from scripts.notifier import AdsMonitor

monitor = AdsMonitor(interval=60, alert_channels=["email", "slack"])
monitor.start()
# 每 60 分钟检查一次，异常时发送通知
```

### 示例 5: 定时任务配置 (crontab)
```bash
# 每天早上 9 点发送日报
0 9 * * * cd /path/to/skill && python scripts/main.py report --type daily

# 每小时检查一次异常
0 * * * * cd /path/to/skill && python scripts/main.py health --alert
```

## Troubleshooting

### 认证错误
- 检查 `GOOGLE_ADS_CLIENT_ID` 和 `GOOGLE_ADS_CLIENT_SECRET` 是否正确
- 确认刷新令牌（refresh_token）有效
- 验证开发者令牌（developer_token）是否被批准

### API 配额问题
- 减少请求频率
- 使用批量查询
- 申请提高配额

### 数据为空
- 确认账户中有活跃的广告系列
- 检查日期范围是否正确
- 验证客户 ID（customer_id）是否正确

## See Also
- Google Ads API 文档：https://developers.google.com/google-ads/api/docs/start
- OAuth 2.0 设置：https://developers.google.com/google-ads/api/docs/oauth
- 指标定义：https://developers.google.com/google-ads/api/fields/v15/overview
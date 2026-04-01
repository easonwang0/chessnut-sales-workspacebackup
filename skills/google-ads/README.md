# Google Ads Skill for OpenClaw

一个功能完整的 Google Ads 账户管理工具，支持广告数据读取、表现分析和优化建议。

## 功能特性

- 📊 **数据读取** - 获取展示次数、点击次数、花费、CPC 等关键指标
- 📈 **表现分析** - 分析广告系列和广告组的表现数据
- 💡 **优化建议** - 基于数据提供智能优化建议
- ⏰ **定时监控** - 支持自动定时检查广告表现
- 🔔 **主动提醒** - 当关键指标异常时主动通知

## 快速开始

### 1. 安装依赖

```bash
cd /root/.openclaw/workspace/skills/google-ads
pip install -r requirements.txt
```

### 2. 配置凭证

按照 `references/setup_guide.md` 获取 Google Ads API 凭证，然后创建配置文件：

```bash
cp assets/config_template.yaml ~/.google-ads-config.yaml
```

编辑配置文件，填入你的凭证信息。

### 3. 验证配置

```bash
python scripts/main.py overview
```

如果配置正确，你会看到账户概览信息。

## 使用示例

### 查看账户概览

```bash
python scripts/main.py overview
```

### 查看广告系列

```bash
# 查看所有广告系列
python scripts/main.py campaigns

# 只查看活跃的
python scripts/main.py campaigns --status enabled

# 限制显示数量
python scripts/main.py campaigns --limit 10
```

### 分析广告表现

```bash
# 分析整体表现
python scripts/main.py analyze

# 分析广告系列
python scripts/main.py analyze --period campaigns
```

### 获取优化建议

```bash
# 获取所有建议
python scripts/main.py recommend

# 只显示前 5 条
python scripts/main.py recommend --limit 5
```

### 检查账户健康

```bash
# 基础健康检查
python scripts/main.py health

# 发现异常时发送警报
python scripts/main.py health --alert
```

### 生成报告

```bash
# 生成日报
python scripts/main.py report --type daily

# 生成周报
python scripts/main.py report --type weekly

# 保存到文件
python scripts/main.py report --type weekly --output weekly-report.json
```

### 启动监控

```bash
# 每 60 分钟检查一次
python scripts/main.py monitor --interval 60
```

### 导出数据

```bash
# 导出所有数据
python scripts/main.py export --output data.json

# 包含关键词数据
python scripts/main.py export --output data.json --keywords

# 包含每日统计
python scripts/main.py export --output data.json --daily
```

## 作为 Python 模块使用

```python
from scripts.google_ads_client import create_client
from scripts.analyzer import analyze_performance, get_recommendations

# 创建客户端
client = create_client()

# 获取账户概览
overview = client.get_account_overview()
print(f"展示次数: {overview.impressions}")
print(f"点击次数: {overview.clicks}")

# 分析表现
analyzer = analyze_performance(client)
campaigns_analysis = analyzer.analyze_campaigns()

# 获取优化建议
recommendations = get_recommendations(client)
for rec in recommendations:
    print(f"[{rec.priority.upper()}] {rec.title}")
```

## 通知配置

### Slack 通知

```yaml
notifications:
  channels:
    slack:
      webhook_url: "https://hooks.slack.com/services/xxx"
      channel: "#ads-alerts"
```

### 邮件通知

```yaml
notifications:
  channels:
    email:
      smtp_host: "smtp.gmail.com"
      smtp_port: 587
      smtp_user: "your-email@gmail.com"
      smtp_password: "your-app-password"
      recipients:
        - "recipient@example.com"
```

## 文件结构

```
google-ads/
├── SKILL.md              # 主配置文件
├── requirements.txt      # Python 依赖
├── assets/
│   └── config_template.yaml  # 配置文件模板
├── scripts/
│   ├── main.py           # 主入口脚本
│   ├── config.py         # 配置加载模块
│   ├── google_ads_client.py  # API 客户端
│   ├── analyzer.py       # 数据分析模块
│   ├── notifier.py       # 通知模块
│   └── utils.py          # 工具函数
└── references/
    ├── setup_guide.md    # 设置指南
    ├── api_guide.md      # API 使用指南
    └── metrics_glossary.md  # 指标术语表
```

## 故障排除

### 认证错误
- 检查 `~/.google-ads-config.yaml` 中的凭证是否正确
- 确认开发者令牌已被批准
- 验证刷新令牌是否有效

### API 配额问题
- 减少请求频率
- 使用批量查询
- 联系 Google 申请提高配额

### 数据为空
- 确认账户中有活跃的广告系列
- 检查日期范围是否正确
- 验证客户 ID 是否正确

## 许可证

MIT License

## 相关链接

- [Google Ads API 文档](https://developers.google.com/google-ads/api/docs/start)
- [Google Cloud Console](https://console.cloud.google.com/)
- [OAuth 2.0 Playground](https://developers.google.com/oauthplayground/)
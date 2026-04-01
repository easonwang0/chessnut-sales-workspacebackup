# Chessnut Workspace Inventory
# 生成时间: 2026-04-01
# 用于新 agent 快速了解工作区结构

## 基本信息
- **公司**: Chessnut (chessnutech.com) — 智能棋盘品牌
- **产品线**: Chessnut Air, Air+, Evo, Pro, Move
- **主要市场**: US, CA, EU, UK, UAE, AU
- **时区**: Asia/Shanghai (GMT+8)

## 工作区结构

```
~/.openclaw/workspace/
├── SOUL.md          # Agent 人格配置
├── USER.md          # 用户信息
├── MEMORY.md        # 长期记忆
├── TOOLS.md         # 🔐 API 密钥和配置（含所有平台 credentials）
├── AGENTS.md        # Agent 工作规范
├── HEARTBEAT.md     # 心跳检查任务
│
├── memory/          # 每日日志
│   ├── 2026-03-11.md
│   ├── 2026-03-19.md
│   ├── 2026-03-20.md
│   ├── 2026-03-29.md
│   ├── 2026-04-01.md
│   └── pr_report_20260314.md
│
├── skills/          # Agent Skills
│   ├── chessnut-ads/           # 四平台广告连接（Google/Meta/Amazon/Bing）
│   ├── chessnut-pr-monitor/    # 舆情监控
│   ├── chessnut-seo-tools/     # SEO 分析（GA4/GSC/SERP）
│   ├── google-ads/             # Google Ads 深度分析
│   ├── chessnut-ads-analyzer/  # Meta/Google Ads 汇总
│   ├── chessnut-ads-playbook/  # 广告投放策略手册
│   ├── chessnut-competitor-analyzer/  # Amazon 竞品分析
│   ├── amazon-competitor-analyzer/    # Amazon 竞品（另一版本）
│   ├── marketing-mode/         # 23项营销技能
│   ├── chessnut-seo-tools/     # SEO 工具
│   ├── proactive-agent/        # 主动 agent 模式
│   ├── self-improving-agent/   # 自我改进
│   ├── ontology/               # 知识图谱
│   └── summarize/              # URL/文件摘要
│
├── content/         # 内容创作
│   └── smart-chess-board-guide-2026*.md
│
├── shopify/         # 🔐 Shopify 相关脚本
├── secrets/         # 🔐 所有敏感文件备份
│   ├── TOOLS.md.bak
│   ├── google-credentials.json.bak
│   ├── google-ads.yaml.bak
│   ├── .env.chessnut.bak
│   ├── openclaw.json.bak
│   └── shopify-*.bak
│
├── import_secrets.sh    # 🔐 一键恢复脚本
│
├── *.py          # 分析脚本
│   ├── gsc_analysis.py / gsc_gap_analysis.py    # Google Search Console
│   ├── analyze_traffic.py / analyze_traffic_period.py  # 流量分析
│   ├── amazon_audit.py     # Amazon listing 审核
│   ├── content_audit.py    # 内容审核
│   ├── pr_monitor.py       # 舆情监控
│   ├── ahrefs_analysis.py  # Ahrefs SEO
│   ├── serp_snapshot.py    # SERP 快照
│   └── test_*.py           # 测试脚本
│
├── *.md           # 报告
│   ├── seo_report.md
│   ├── PR_Report_2026-03-22.md
│   ├── PR_SUMMARY.md
│   ├── amazon-listing-audit-2026-03-31.md
│   ├── amazon_health_check_2026-03-30.md
│   └── Meta_API_Setup_Guide.md
│
└── *.csv          # 数据
    └── chessnut_keywords.csv
```

## 平台连接状态

| 平台 | 状态 | 凭证位置 |
|------|------|---------|
| Google Ads | ✅ | TOOLS.md + google-credentials.json |
| Google Analytics 4 | ✅ | google-credentials.json |
| Google Search Console | ✅ | google-credentials.json |
| Meta (FB/IG) Ads | ✅ | TOOLS.md (token expires ~60d) |
| Amazon SP-API | ✅ | TOOLS.md (EU + NA) |
| Bing Ads | ✅ | TOOLS.md |
| Shopify | ✅ | shopify/ + secrets/ |

## 恢复步骤

```bash
cd ~/.openclaw/workspace
bash import_secrets.sh              # 1. 恢复密钥
ln -s $(pwd)/skills/* ~/.nvm/versions/node/v22.22.0/lib/node_modules/openclaw/skills/  # 2. 安装 skills
openclaw gateway restart             # 3. 重启
```

## GitHub 仓库

- Skills 备份: https://github.com/easonwang0/chessnut-ads
- 舆情监控: https://github.com/easonwang0/chessnut-pr-monitor
- 完整 Workspace: https://github.com/easonwang0/chessnut-sales-workspacebackup

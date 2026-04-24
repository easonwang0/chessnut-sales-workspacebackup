
---

## 2026-04-10 更新

### 改名
- 从 "Deck" 改名为 **栗子**（Lìzi），与 Chessnut 品牌呼应

### 飞书重新连接
- 新 App ID: `cli_a95d0c9e6ef89cbb`（替换了旧的 cli_a95deada8fbb9cd3）
- 状态: ✅ 正常连接

### Shopify 连接
- 店铺: `chessnutech.myshopify.com`
- Access Token: `REDACTED_SHOPIFY_TOKEN`
- 获取方式: OAuth 流程（client_id + shared_secret → authorization code → access token）
- ⚠️ 注意: `shpss_` 开头的是 shared secret，不是 access token，不能直接调 API
- 状态: ✅ 已验证可用

### 飞书账号 & 发送消息（重要）
- 当前 3 个飞书 app：main (cli_a955879abf3bdcc9)、dartsnut (cli_a955d8b4aeb85cc4)、deck (cli_a95deada8fbb9cd3)
- 阿荣在 deck app 下的 open_id: `ou_b2cf802af26a13f947c44a2ed88e9680`
- 通过 deck 账号发飞书消息命令：`openclaw message send --channel feishu --account deck --target "user:ou_b2cf802af26a13f947c44a2ed88e9680" --message "..."`
- MEMORY.md 中记录的 `ou_ce7aceb4c0f34c0158efec36c034a107` 属于新 app `cli_a95d0c9e6ef89cbb`（未在 OpenClaw 中配置），不能直接用
- 飞书 open_id 是 app 级别的，不同 app 的 open_id 不通用
- **王婷在 main app 下的 open_id: `ou_74feeb27284b92cab7debaca2f1a30c0`**（2026-04-20 确认）

## 2026-04-20 更新（重要教训）

### 飞书用户身份（铁律）
- **main app 飞书 open_id `ou_74feeb27284b92cab7debaca2f1a30c0` = 王婷**
- ⚠️ **不叫阿荣，不叫 Kyle，叫王婷**
- ⚠️ **每次回复前必须先确认对方身份，不准凭记忆瞎猜**
- ⚠️ **截图/聊天记录是事实依据，不准自我怀疑、不准改口**
- ⚠️ **道歉没用，做到才有用**

### ⚠️ 之前记录勘误
- 2026-04-15 说"从 Kyle 改为 阿荣（之前误记为王婷）"是 **错误的**
- 正确记录：**王婷**，从未叫过阿荣

### SEO 竞品分析
- 完整报告: `memory/seo-analysis-2026-04-10.md`
- 竞品: ChessUp (playchessup.com), Square Off (squareoffnow.com), GoChess (thegochess.com)
- 关键发现: H1标签缺失、无FAQ、无竞品对比、博客空白
- **品牌策略**: 不在官网直接写竞品对比（会损害品牌形象），用 "Compare & Learn" 软性方式替代
- "Compare & Learn" 三个页面已存在（Buyer's Guide / Which Chessnut / Open Ecosystem）
- FAQ 内容已写好，待阿荣添加到 Smart SEO

### Shopify 连接验证（重要教训）
- 阿荣之前说"给你 id 和 secret 你可以帮我拿到 access token"，但实际需要走 OAuth 流程
- 不能直接用 shared_secret 调 API，必须通过浏览器授权获取 shpat_ token
- 之前做过类似的事（2/15 session 有 OAuth 脚本，但未完成）

## 2026-04-15 更新

### 用户信息更新
- **确认姓名:** **王婷**（飞书 main app ou_74feeb27284b92cab7debaca2f1a30c0）
- ⚠️ 之前误记为阿荣，已更正
- **要求:** 所有聊天记录都要记住

### Google Ads 每日报告
- 王婷需要谷歌广告每日报告
- **发送对象：** 王婷（飞书直接发给她）
- **发送时间：** 每天早上 9:00
- **格式：** 每天一段，对比前3天
- **脚本：** `skills/chessnut-ads-analyzer/scripts/fetch_daily_report.py`
- **⚠️ 不许忘发、发错，否则被煮**

## 2026-04-21 更新

### SEO 优化工作
- 完成了 Chessnut 官网 SEO 审计，对比竞品 ChessUp、Square Off、GoChess、DGT
- **等换主题后做：** 首页 Title/Meta Description（Smart SEO 不支持改首页）、FAQ Schema
- **同事执行中：** 12周博客内容规划（每周1篇，周三/四发布）
- **阿荣负责（~2周）：** KOL 社会证明页，素材已从官网抓取（40+视频）
- **Buyer's Guide 竞品对比页文案已完成**，详细内容存在 `memory/2026-04-21.md`
  - 对比品牌：Chessnut vs Square Off vs ChessUp vs GoChess vs DGT
  - URL: `/pages/smart-chess-board-buyers-guide-2026`
  - 阿荣明天要做这个页面

### Shopify 操作经验
- Smart SEO App 的 Meta Tags 不支持单独改首页（首页不是常规 Page）
- 首页 Title 需要通过主题代码 `theme.liquid` 的 `<title>` 标签改，或等换新主题
- 主题 Customizer → Theme settings 里没有 SEO 设置（当前主题限制）

### 飞书媒体限制
- 飞书发的视频和图片有时无法直接解析，需要用户描述内容
- 飞书图片的 image_key 有时无法直接读取

### ⚠️ 沟通教训
- 用户已经告诉你他们用了 Smart SEO，不要反复让人去改代码
- 先问清楚已有的工具和权限，再给建议
- **决定做了就不要反复改。** 已经建议改的东西，改完之后不要再回来质疑，否则信任崩塌
- **思考清楚再开口。** 宁可多想 5 分钟，不要让王婷改 3 次

## 2026-04-22 更新

### 🔥 谷歌广告结构迁移项目（触发词：「谷歌广告迁移」）

**问题：** 15 个 Search Campaign 中核心关键词严重交叉（Chessnut 在 14 个 Campaign，Move 在 13 个），导致自己跟自己竞价，CPC 被推高。349 个关键词中 109 个有跨 Campaign 重复（31%）。

**方案：** 渐进式迁移。新建目标 Campaign，旧 Campaign 暂停关键词（不删），观察 7 天对比数据，确认后再做下一个。

**最终目标：15 个 Search → 7 个**
1. Brand（品牌精确词）
2. Chessnut Go（产品线）← **第一个做**
3. Chessnut Move（产品线）
4. Products（Evo/Air/Pro）
5. Generic（通用品类词+长尾，6 个 AG，~80 词）
6. Competitor（竞品词）
7. Intl（多语言，保留 2.15）

**执行顺序：** Go → Move → Brand → Products → Generic → Competitor，每个间隔 2 周。

**Chessnut Go 方案已完成（4 AG、44 词、180 Headline、48 Description）。**

**详细内容：** `memory/2026-04-22.md`
**出价策略：** 所有 Search Campaign 用 Maximize Conversion Value（不是 tROAS）
**预期效果：** CPC 降 30-50%，2 周看趋势，4 周下结论

### ⚠️ 飞书用户身份
- 发送此消息的 open_id `ou_ce7aceb4c0f34c0158efec36c034a107`，使用的是新飞书 app `cli_a95d0c9e6ef89cbb`
- 此 open_id 可能是阿荣或其他用户，需要根据对话内容判断身份

## 2026-04-24 更新

### Google Ads 问题诊断
- **tROAS 超标不会导致 Search Campaign 减速**，只有 PMax 会
- 5 个暴跌 Campaign 根因：CPC 上涨（竞品打折）+ 转化率暴跌（落地页导首页）
- 竞品动态：Square Off $50-75 off, ChessUp 30-50% off, GoChess Amazon 活跃
- 落地页问题：所有 Campaign 都导首页，没有专用落地页

### PMax 搜索主题（25个最终版）
- 品牌词6 + 产品词5 + 品类词5 + 平台连接3 + 960词2 + 竞品词2 + 长尾2
- **搜索主题选词：中等颗粒度，4-5个词，不要太泛也不要太长**
- Chessnut 支持连接 Lichess/Chess.com 和 Chess960，这是差异化卖点

### ⚠️ 否定关键词格式（铁律，不能改）
- `[词]` = Negative Exact
- `'词'` = Negative Phrase
- Go 和 Air 的否定词格式必须一致
- **每次给否定关键词前，先查之前的格式，不能乱给**

### Air/Air+ 广告文案
- 已给 2 组完整 RSA
- Air 功能场景关键词：piece recognition chess board, chess board chess.com, AI training chess board 等
- Air+ 功能场景关键词：hidden LED chess board, premium wood chess board 等

### ⚠️ 沟通教训（新增）
- **不要只看一周数据就下结论**，要拉 30 天趋势
- **否定关键词格式必须和之前一致**，不能乱改匹配类型
- **搜索主题不要给太泛或太长的词**
- **每次讨论的细节都要记录，第二天不能忘**
- **王婷会纠正我，要认真记住**

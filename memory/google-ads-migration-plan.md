# Google Ads Search Campaign 结构迁移方案

> 账户 ID: 2000510629
> 制定日期: 2026-04-22
> 触发词: 「谷歌广告迁移」

---

## 一、现状诊断

| 指标 | 数值 |
|------|------|
| Search Campaign 数量 | 15 个（全部 ENABLED） |
| Ad Group 数量 | 45+ 个 |
| 有展示的关键词 | 349 个 |
| 跨 Campaign 重复关键词 | 109 个（31%） |
| 月度总花费 | ~$22,000 |
| 月度总点击 | ~27,000 |
| 出价策略 | 全部 Maximize Conversion Value |

### 核心关键词重复情况

| 关键词 | 出现在多少个 AdGroup |
|--------|---------------------|
| Chessnut | **26** 个组 |
| Chessnut Move | **20** 个组 |
| Chessnut Evo | **27** 个组 |
| Chessnut Air | **15** 个组 |
| Chessnut Air+ | **19** 个组 |
| Chessnut Go | **20** 个组 |

---

## 二、目标结构（15 → 7 个 Search Campaign）

```
📁 Brand            ← Chessnut / chestnut / chesnut（品牌精确词）
📁 Chessnut Go      ← Go 产品线（第一个执行）
📁 Chessnut Move    ← Move 产品线
📁 Products         ← Evo / Air / Air+ / Pro / Chessboard
📁 Generic          ← 通用品类词 + 功能词 + 长尾（最大组）
📁 Competitor       ← Square Off / ChessUp / DGT / GoChess
📁 Intl             ← 西/德/法/意/波语种词（保留 2.15）
```

PMax、Demand Gen、YouTube 等非 Search Campaign 不动。

### 执行顺序

Go → Move → Brand → Products → Generic → Competitor，每个间隔 2 周，8-10 周全部完成。

---

## 三、Chessnut Go Campaign 方案（第一个执行）

### 3.1 Campaign 设置

| 设置项 | 值 |
|--------|-----|
| 名称 | `Product-Chessnut Go-2026-04` |
| 出价策略 | Maximize Conversion Value |
| 预算 | $30/天 |
| 地域 | 全球 |
| 网络 | Search Network |

### 3.2 Ad Group 结构

```
📁 Product-Chessnut Go-2026-04
├── AG1: 品牌精确（2 词，Exact）
├── AG2: 产品变体+拼错（12 词，Exact+Phrase）
├── AG3: 功能场景（15 词，Phrase）
└── AG4: 竞品对比（15 词，Exact+Phrase）
```

### 3.3 关键词清单

#### AG1：品牌精确

| # | 关键词 | 匹配类型 |
|---|--------|---------|
| 1 | `Chessnut Go` | Exact |
| 2 | `chessnut go` | Exact |

#### AG2：产品变体+拼错

| # | 关键词 | 匹配类型 |
|---|--------|---------|
| 1 | `chestnut go` | Exact |
| 2 | `chess nut go` | Exact |
| 3 | `chesnut go` | Exact |
| 4 | `chessnut go chessboard` | Exact |
| 5 | `chessnut go board` | Exact |
| 6 | `chessnutgo` | Exact |
| 7 | `chestnut go chess board` | Phrase |
| 8 | `chestnut go chess set` | Phrase |
| 9 | `chessnut go chess board` | Phrase |
| 10 | `chessnut go chess set` | Phrase |
| 11 | `chessnut go board game` | Phrase |
| 12 | `chessnut go magnetic board` | Phrase |

#### AG3：功能场景

| # | 关键词 | 匹配类型 |
|---|--------|---------|
| 1 | `portable chess board` | Phrase |
| 2 | `portable smart chess board` | Phrase |
| 3 | `travel chess set` | Phrase |
| 4 | `travel chess board` | Phrase |
| 5 | `bluetooth chessboard` | Exact |
| 6 | `bluetooth chess board` | Phrase |
| 7 | `magnetic smart chess board` | Phrase |
| 8 | `magnetic chess board` | Phrase |
| 9 | `compact chess board` | Phrase |
| 10 | `chess board for travel` | Phrase |
| 11 | `portable electronic chess board` | Phrase |
| 12 | `smart chess board bluetooth` | Phrase |
| 13 | `small smart chess board` | Phrase |
| 14 | `ai chess board portable` | Phrase |
| 15 | `chess board with app` | Phrase |

#### AG4：竞品对比

| # | 关键词 | 匹配类型 |
|---|--------|---------|
| 1 | `gochess` | Exact |
| 2 | `go chess` | Exact |
| 3 | `chessup 2` | Exact |
| 4 | `chess up 2` | Exact |
| 5 | `gochess review` | Phrase |
| 6 | `go chess smart board` | Phrase |
| 7 | `go chess smart board app` | Phrase |
| 8 | `chessnut go vs air` | Phrase |
| 9 | `gochess vs chessnut` | Phrase |
| 10 | `dgt chess board` | Phrase |
| 11 | `dgt electronic chess board` | Phrase |
| 12 | `square off chessboard` | Phrase |
| 13 | `best smart chess board` | Phrase |
| 14 | `best portable chess board` | Phrase |
| 15 | `smart chess board comparison` | Phrase |

### 3.4 Negative Keywords（Campaign 级别）

| # | 否定词 | 匹配类型 |
|---|--------|---------|
| 1 | `move` | Negative Exact |
| 2 | `evo` | Negative Exact |
| 3 | `air` | Negative Phrase |
| 4 | `pro` | Negative Phrase |
| 5 | `plus` | Negative Phrase |
| 6 | `air+` | Negative Exact |

---

## 四、广告素材（每 AG 3 条 RSA = 共 12 条广告）

### AG1 Ad1 — 主打「智能便携」

**Headlines（15）：**

| # | Headline |
|---|----------|
| H1 | Chessnut Go - Smart Chess Board |
| H2 | Play AI Chess Anywhere |
| H3 | Portable Smart Chessboard |
| H4 | Chess That Goes With You |
| H5 | Stockfish AI Built In |
| H6 | Chessnut Go From $129 |
| H7 | The Smart Travel Chess |
| H8 | Auto-Reset Magnetic Set |
| H9 | Official Chessnut Store |
| H10 | Free Shipping Worldwide |
| H11 | Best Portable AI Chess |
| H12 | 20-Hour Battery Life |
| H13 | Shop Chessnut Go Now |
| H14 | Chessnut Go - Buy Direct |
| H15 | 100K+ Happy Players |

**Descriptions（4）：**

| # | Description |
|---|-------------|
| D1 | Chessnut Go: the portable AI chess board. Play Stockfish, learn, and enjoy chess wherever you go. |
| D2 | Magnetic auto-reset pieces, 20-hour battery, Bluetooth app. The smartest travel chessboard ever. |
| D3 | Official Chessnut Go store. Best price guaranteed, worldwide free shipping, and full warranty. |
| D4 | Take your chess game anywhere. Chessnut Go connects to the app for AI play and online matches. |

### AG1 Ad2 — 主打「价格+价值」

**Headlines（15）：**

| # | Headline |
|---|----------|
| H1 | Chessnut Go - Only $129 |
| H2 | Best Price Online Today |
| H3 | Smart Chess Under $130 |
| H4 | Free Shipping Chessnut Go |
| H5 | Chessnut Go Deal - Save Now |
| H6 | Cheapest Smart Chessboard? |
| H7 | Compare Chessnut Go Price |
| H8 | Buy Direct & Save More |
| H9 | Chessnut Go - Official Deal |
| H10 | Smart Chess Made Affordable |
| H11 | Top-Rated Chessnut Go |
| H12 | Price Match Guaranteed |
| H13 | Shop Now - Chessnut Go |
| H14 | Best Value AI Chessboard |
| H15 | Limited Time Chessnut Go |

**Descriptions（4）：**

| # | Description |
|---|-------------|
| D1 | Get Chessnut Go at the best price. Direct from the official store with free shipping worldwide. |
| D2 | Why pay more? Chessnut Go delivers premium smart chess features at an unbeatable price point. |
| D3 | Chessnut Go: Stockfish AI, magnetic pieces, app control - all for under $130. Order today. |
| D4 | Price match guaranteed. Official Chessnut Go store with warranty, support, and fast delivery. |

### AG1 Ad3 — 主打「功能+差异化」

**Headlines（15）：**

| # | Headline |
|---|----------|
| H1 | Chessnut Go - Why It Wins |
| H2 | Magnetic Auto-Reset Chess |
| H3 | 20 Hours Battery Chessnut |
| H4 | Stockfish 16 Chess Engine |
| H5 | Bluetooth Chessnut Go |
| H6 | App-Controlled Smart Board |
| H7 | Play Online With Chessnut |
| H8 | Lightweight Travel Chess |
| H9 | Chessnut Go vs Others |
| H10 | AI Chess That Learns You |
| H11 | Built for Chess Lovers |
| H12 | Chessnut Go - Try It Now |
| H13 | Smart Chess Reimagined |
| H14 | Chessnut Go - #1 Choice |
| H15 | See Chessnut Go Reviews |

**Descriptions（4）：**

| # | Description |
|---|-------------|
| D1 | Stockfish 16 engine, magnetic auto-reset, Bluetooth, 20h battery. Chessnut Go does it all. |
| D2 | Lightweight, portable, and powered by the world's strongest chess AI. See why pros love it. |
| D3 | Join 100,000+ chess players. Chessnut Go reviews rate it the best portable smart chessboard. |
| D4 | Play AI, play online, play anywhere. Chessnut Go is the chess board that travels with you. |

---

### AG2 Ad1 — 捕获拼错流量

**Headlines（15）：**

| # | Headline |
|---|----------|
| H1 | Chestnut Go - It's Chessnut! |
| H2 | Chessnut Go Official Board |
| H3 | You Mean Chessnut Go? |
| H4 | Chessnut Go - Get Yours Now |
| H5 | The Real Chessnut Go Board |
| H6 | Chessnut Go - Buy Official |
| H7 | Chestnut Chess = Chessnut |
| H8 | Chessnut Go From $129 |
| H9 | Smart Chessnut Go Board |
| H10 | Official Chessnut Go Store |
| H11 | Chessnut Go - Free Shipping |
| H12 | Chessnut Go Smart Chessboard |
| H13 | Chessnut Go Chess Board |
| H14 | Chessnut Go Is Here |
| H15 | Chessnut Go - Order Today |

**Descriptions（4）：**

| # | Description |
|---|-------------|
| D1 | Looking for Chestnut Go? You mean Chessnut Go! The official portable smart chessboard from $129. |
| D2 | Chessnut Go chessboard: magnetic pieces, AI engine, Bluetooth. Official store with warranty. |
| D3 | Whether you call it Chestnut or Chessnut - the Go is the smartest portable chess board. |
| D4 | Found the right spelling? Now get the board. Chessnut Go ships free worldwide from our store. |

### AG2 Ad2 — 产品名称变体

**Headlines（15）：**

| # | Headline |
|---|----------|
| H1 | Chessnut Go Board - $129 |
| H2 | ChessnutGo Smart Board |
| H3 | Chestnut Go Chess Board |
| H4 | Chess Nut Go - Official |
| H5 | Chessnut Go Chessboard |
| H6 | Smart Board by Chessnut |
| H7 | Go Chessnut - Buy Now |
| H8 | Chessnut Go - AI Board |
| H9 | Chestnut Chess Board |
| H10 | Official Chessnut Board |
| H11 | Chessnut Go - Best Price |
| H12 | Chessnut Go Chess Set |
| H13 | Chessnut Go Travel Board |
| H14 | Chessnut Go - Free Ship |
| H15 | ChessnutGo Board - Shop |

**Descriptions（4）：**

| # | Description |
|---|-------------|
| D1 | Chessnut Go board - the portable smart chessboard with magnetic pieces and Stockfish AI engine. |
| D2 | Chestnut, Chess Nut, Chessnut - whatever you call it, Go is the best portable chess board. |
| D3 | Chessnut Go chess set: compact, magnetic, smart. Connects to the app for AI and online play. |
| D4 | The official Chessnut Go chessboard. From $129 with free shipping and full manufacturer warranty. |

### AG2 Ad3 — 长尾名称变体

**Headlines（15）：**

| # | Headline |
|---|----------|
| H1 | Chestnut Go Chess Set |
| H2 | Chessnut Go - Find It Here |
| H3 | Chessnut Go Magnetic Board |
| H4 | Go Chessnut Smart Board |
| H5 | Chessnut Go - The Original |
| H6 | Chestnut Smart Chessboard |
| H7 | Chessnut Go - App Enabled |
| H8 | Chessnut Go Portable Board |
| H9 | Chessnut Go - Buy Authentic |
| H10 | The Chessnut Go You Want |
| H11 | Chessnut Go - Direct Store |
| H12 | Chessnut Go - In Stock Now |
| H13 | Chestnut Go - Chessnut Go |
| H14 | ChessnutGo Board Official |
| H15 | Chessnut Go - Ships Today |

**Descriptions（4）：**

| # | Description |
|---|-------------|
| D1 | You found it - the official Chessnut Go. Magnetic smart chessboard with AI and app control. |
| D2 | Chestnut Go, Chess Nut Go - it's all Chessnut Go. The portable smart board from $129. |
| D3 | Authentic Chessnut Go chess set. Magnetic pieces, Bluetooth, 20h battery. Order from official store. |
| D4 | Don't settle for knockoffs. Get the real Chessnut Go with warranty and free global shipping. |

---

### AG3 Ad1 — 主打「旅行便携」

**Headlines（15）：**

| # | Headline |
|---|----------|
| H1 | Best Travel Chess Board |
| H2 | Portable Smart Chessboard |
| H3 | Chessnut Go - Travel Size |
| H4 | Chess On The Go - Literally |
| H5 | Compact AI Chess Board |
| H6 | Take Chessnut Anywhere |
| H7 | Travel Chess With AI |
| H8 | Pocket-Sized Smart Chess |
| H9 | Chessnut Go - Fits Your Bag |
| H10 | Portable Chessnut Go |
| H11 | Play Chess While Traveling |
| H12 | Lightweight Smart Chess |
| H13 | Chessnut Go - Always Ready |
| H14 | Travel-Friendly Chessboard |
| H15 | Chessnut Go From $129 |

**Descriptions（4）：**

| # | Description |
|---|-------------|
| D1 | The best travel chess board? Chessnut Go. Compact, magnetic, AI-powered. Play anywhere you go. |
| D2 | Fits in your bag, plays like a pro. Chessnut Go: portable smart chess with Stockfish AI built in. |
| D3 | Coffee shop, airplane, hotel - Chessnut Go goes everywhere. 20-hour battery, magnetic pieces. |
| D4 | Looking for a portable chess board? Chessnut Go is the smartest, most compact option at $129. |

### AG3 Ad2 — 主打「蓝牙+App」

**Headlines（15）：**

| # | Headline |
|---|----------|
| H1 | Bluetooth Chess Board |
| H2 | App-Controlled Smart Chess |
| H3 | Chessnut Go - Connects Easy |
| H4 | Play Online On Real Board |
| H5 | Smart Chess With App |
| H6 | Chessnut App + Go Board |
| H7 | Sync Board To Your Phone |
| H8 | Chessnut Go Bluetooth |
| H9 | Real Board, Online Play |
| H10 | Chessnut Go - App Enabled |
| H11 | Connected Chess Experience |
| H12 | Chessnut Go - Smart Sync |
| H13 | Bluetooth Smart Chessboard |
| H14 | Pair & Play - Chessnut Go |
| H15 | Chessnut Go From $129 |

**Descriptions（4）：**

| # | Description |
|---|-------------|
| D1 | Connect Chessnut Go via Bluetooth. Play on a real board with online opponents through the app. |
| D2 | App-controlled smart chess. Chessnut Go syncs with your phone for AI games and online matches. |
| D3 | The best Bluetooth chessboard. Chessnut Go pairs instantly for seamless connected chess play. |
| D4 | Real pieces, digital opponents. Chessnut Go's Bluetooth connects you to millions of players. |

### AG3 Ad3 — 主打「磁吸+电池」

**Headlines（15）：**

| # | Headline |
|---|----------|
| H1 | Magnetic Auto-Reset Chess |
| H2 | 20-Hour Battery Chess Board |
| H3 | Chessnut Go - Never Loses |
| H4 | Self-Resetting Chess Pieces |
| H5 | Long Battery Smart Chess |
| H6 | Magnetic Smart Chessboard |
| H7 | Play All Day - Chessnut Go |
| H8 | No More Lost Chess Pieces |
| H9 | Chessnut Go - Magnetic Set |
| H10 | Rechargeable Chess Board |
| H11 | Auto-Reset Magnetic Board |
| H12 | Chessnut Go - All Day Play |
| H13 | Magnetic Chessnut Go Board |
| H14 | 20 Hours Of Chess Play |
| H15 | Chessnut Go From $129 |

**Descriptions（4）：**

| # | Description |
|---|-------------|
| D1 | Magnetic pieces that never get lost. Chessnut Go auto-resets for instant game starts. From $129. |
| D2 | 20-hour battery means all-day chess. Magnetic auto-reset pieces. Chessnut Go is built to last. |
| D3 | Forget fiddly pieces. Chessnut Go's magnetic board keeps everything in place. 20h battery life. |
| D4 | Self-resetting magnetic pieces + 20-hour rechargeable battery = the ultimate chess experience. |

---

### AG4 Ad1 — 主打「拦截 GoChess」

**Headlines（15）：**

| # | Headline |
|---|----------|
| H1 | Chessnut Go vs GoChess |
| H2 | Better Than GoChess |
| H3 | Why Chessnut Beats GoChess |
| H4 | Chessnut Go - Smarter Pick |
| H5 | GoChess Alternative - $129 |
| H6 | Chessnut Go Wins On AI |
| H7 | Chessnut > GoChess - Here's |
| H8 | Don't Buy GoChess - Read |
| H9 | Chessnut Go - Better Value |
| H10 | GoChess Comparison - See |
| H11 | Chessnut Go: More Features |
| H12 | Switch To Chessnut Go |
| H13 | Chessnut Go - See The Gap |
| H14 | GoChess vs Chessnut Go |
| H15 | Chessnut Go From $129 |

**Descriptions（4）：**

| # | Description |
|---|-------------|
| D1 | Chessnut Go vs GoChess: stronger Stockfish AI, better battery, magnetic pieces, lower price. |
| D2 | Comparing GoChess? Chessnut Go offers more features at a better price. See the full comparison. |
| D3 | Why 100K+ players chose Chessnut over GoChess. Better AI, better app, better experience overall. |
| D4 | Don't just take our word - compare Chessnut Go and GoChess side by side. The answer is clear. |

### AG4 Ad2 — 主打「vs ChessUp/DGT」

**Headlines（15）：**

| # | Headline |
|---|----------|
| H1 | Chessnut Go vs ChessUp |
| H2 | Better Than DGT Board |
| H3 | Chessnut vs ChessUp 2 |
| H4 | Chessnut Go - Best Choice |
| H5 | Why Not ChessUp? Read This |
| H6 | DGT Alternative - Chessnut |
| H7 | Chessnut Beats ChessUp |
| H8 | Chessnut Go - Best AI Board |
| H9 | ChessUp vs Chessnut Go |
| H10 | DGT vs Chessnut - Compare |
| H11 | Chessnut Go Wins Again |
| H12 | Chessnut: Better Than All |
| H13 | See Chessnut Go Comparison |
| H14 | Chessnut Go - #1 Ranked |
| H15 | Chessnut Go From $129 |

**Descriptions（4）：**

| # | Description |
|---|-------------|
| D1 | Chessnut Go vs ChessUp vs DGT: stronger AI, magnetic pieces, longer battery. Best value overall. |
| D2 | Why settle for ChessUp or DGT? Chessnut Go packs more tech into a smaller, cheaper package. |
| D3 | The smart chess board comparison: Chessnut Go beats ChessUp on AI, DGT on portability. Clear win. |
| D4 | Comparing ChessUp 2 and DGT? Chessnut Go offers Stockfish AI, Bluetooth, magnetic - from $129. |

### AG4 Ad3 — 主打「综合对比+社会证明」

**Headlines（15）：**

| # | Headline |
|---|----------|
| H1 | #1 Smart Chess Board 2026 |
| H2 | Best Smart Chess - Chessnut |
| H3 | Chessnut Go - Top Rated |
| H4 | 100K+ Players Choose Chessnut |
| H5 | Chessnut Go - 5-Star Reviews |
| H6 | Why Pros Pick Chessnut Go |
| H7 | Chessnut Go - Award Winner |
| H8 | See Why Chessnut Wins |
| H9 | Chessnut Go - Most Loved |
| H10 | Chessnut Go - Try Risk Free |
| H11 | Best Rated Chess Board |
| H12 | Chessnut Go - Read Reviews |
| H13 | Chessnut Go - Pro Choice |
| H14 | Chessnut Go - Expert Picks |
| H15 | Chessnut Go From $129 |

**Descriptions（4）：**

| # | Description |
|---|-------------|
| D1 | Rated #1 smart chessboard of 2026. 100,000+ players, 5-star reviews. Try Chessnut Go risk-free. |
| D2 | Why do pros and experts pick Chessnut Go? Best AI, best build, best app. See the full review. |
| D3 | Don't just compare specs - compare results. Chessnut Go: top-rated by players and experts alike. |
| D4 | Chessnut Go: the smart chess board that wins every comparison. Free shipping, try it today. |

---

## 五、旧 Campaign 需要添加的 Negative Keywords

在以下 14 个旧 Campaign 中，各添加 3 条 **Campaign-level Negative Exact**：

```
[chessnut go]
[chestnut go]
[chess nut go]
```

需要添加的 Campaign：
1. Sales-Search-美国-25-12-12YR
2. Sales-Search-24-12-3
3. Sales-Search-25-2.19
4. Sales-Search-11.13
5. Sales-Search-Air/Plus-10.7
6. Sales-Search--26-1-5YR
7. Sales-Search-2.15
8. Sales-Search-26-1-15YR
9. Sales-Search-26-1-20YR
10. Sales-Search-26-4-9
11. Sales-Search-YR-25-11-24普词
12. Sales-Search-AR-11-19-竞品关键词
13. Sales-Search--25-12-25-YR
14. Website traffic-Search-24-5.9

---

## 六、执行步骤

### 第 1 步：创建 Go Campaign（10 分钟）
1. 新建 Campaign: `Product-Chessnut Go-2026-04`
2. 出价策略: Maximize Conversion Value
3. 预算: $30/天
4. 创建 4 个 Ad Group，输入上述关键词
5. 每个 AG 写 3 条 RSA（上述 180 个 Headline + 48 个 Description）
6. 设置 Campaign-level Negative Keywords
7. 上线

### 第 2 步：给旧 Campaign 加 Negative（5-10 分钟）
1. 逐个进入上述 14 个 Campaign
2. 进入 Settings → Negative Keywords → Campaign level
3. 添加 `[chessnut go]` / `[chestnut go]` / `[chess nut go]`（Exact Match）
4. 或使用 Google Ads Editor 批量操作

### 第 3 步：观察期（7 天）
- Day 1-2: 确认新 Campaign 有展示
- Day 3-4: 检查 CPC 和转化情况
- Day 7: 对比新旧数据

### 第 4 步：判断（Day 7）
- ROAS ≥ 4 → 成功，继续观察至 Day 14
- ROAS 2-4 → 调整广告素材
- ROAS < 2 → 考虑恢复旧 Campaign 的 Negative

---

## 七、后续 Campaign 参考

### Chessnut Move（第 2 个）
核心词：`Chessnut Move` / `chestnut move` / `chess nut move`
品类词：`self moving chess set` / `self playing chess board` / `automatic chessboard` / `robotic chess board`

### Brand（第 3 个）
核心词：`Chessnut` / `chestnut` / `chesnut` / `chessnut tech` / `buy chessnut`
支持词：`chessnut reviews` / `chessnut support` / `chessnut official website`

### Products（第 4 个）
- AG1: Chessnut Evo 相关词
- AG2: Chessnut Air / Air+ 相关词
- AG3: Chessnut Pro 相关词
- AG4: Chessnut Chessboard 相关词

### Generic（第 5 个）
- AG1: 电子棋盘品类词
- AG2: AI / 智能棋盘词
- AG3: 棋具通用词
- AG4: 学习 / 培训词
- AG5: 功能 / 特性词
- AG6: 其他泛词

### Competitor（第 6 个）
- AG1: Square Off 相关词
- AG2: ChessUp 相关词
- AG3: DGT 相关词
- AG4: GoChess / 其他竞品词

---

## 八、预期效果

| 指标 | 迁移前 | 迁移后预估 |
|------|--------|-----------|
| Search Campaign 数量 | 15 | 7 |
| 跨组重复关键词 | 109 | 0 |
| 品牌词平均 CPC | $0.30-$1.73 波动 | $0.40-$0.65 稳定 |
| 品牌词 CPC 降幅 | — | 30-50% |
| 整体结构清晰度 | 碎片化 | 各司其职 |

---

## 九、时间线

| 周次 | 动作 |
|------|------|
| Week 1-2 | Chessnut Go 迁移 + 观察 |
| Week 3-4 | Chessnut Move 迁移 |
| Week 5-6 | Brand 迁移 |
| Week 7-8 | Products (Evo/Air/Pro) 迁移 |
| Week 9-10 | Generic + Competitor 迁移 |

全部完成预计 **8-10 周**。

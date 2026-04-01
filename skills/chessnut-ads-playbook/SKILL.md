---
name: chessnut-ads-playbook
description: Chessnut 谷歌广告专属高阶投流和优化手册。记录了2026年3月17日的深度账户诊断、高客单价ROAS导向优化策略、PMax品牌词剥离法，以及精准拦截 Square Off/DGT/ChessUp/GoChess 的竞品广告组结构搭建方案。用于后续复盘、出海硬件投流策略参考和新入职投手培训。
---

# Chessnut 谷歌广告投流与优化实战手册 (Ads Playbook)

**最后更新日期：** 2026-03-17
**核心目标：** 以 ROAS 和最终购买价值为导向，优化全量账户，停止盲目烧钱，并构建高转化护城河。

## 核心诊断与认知颠覆 (Core Diagnostics)

### 1. 致命误区：只看 CPA，忽略 ROAS
对于客单价极高（$300-$1000+）的智能硬件出海，**电商看 CPA 容易被“加购”等微转化误导，看 ROAS 才是唯一真理。**
*   **误判修正：** 初期仅看 CPA 发现 PMax 花费 $58.99 极高，但拉取 `conversions_value` 后发现，多个 PMax 和 Search 系列的真实 ROAS 稳定在 **5.0 ~ 10.0** 之间（投 1 赚 5 甚至是 10），属于极度健康的盈利盘！
*   **销冠系列：** `Sales-Search-美国-25-12-12YR` (花费: $2,011 | 转化价值: $20,203 | ROAS: 10.04)

### 2. 立即止血的两个红线操作
1.  **停用 `Website traffic` 目标：** 绝不使用“网站流量”目标投电商网站。会引来大量“只看不买”的低意向机器人或误触流量。统一修改目标为 **"Sales"**。
2.  **停用 `Leads` 目标的 PMax：** 同样不适用高客单价卖货，立即降级/暂停。

---

## 核心优化策略一：PMax “品牌词剥离”护城河 (Brand Exclusions)

PMax 系列往往会去抢夺原本就打算买 `Chessnut` 的用户的功劳，导致其“假性高 ROAS”。

**策略动作：**
不使用“账户级否定词”，而是在 PMax **系列设置**中添加“品牌排除规则 (Brand Exclusions)”。
1.  在 PMax 广告系列设置 -> 其他设置 -> 品牌排除规则。
2.  新建品牌列表，搜索或申请添加 `Chessnut`，并勾选应用。
3.  **注意：** PMax 剥离品牌词后，头两周 CPA 必然上升、ROAS 必然下降，这是逼迫系统去寻找非品牌增量（拉新换血）的正常学习期，不要恐慌。
4.  **承接：** 让纯品牌词搜索广告（Brand Search）以极高的份额（Impression Share）去承接这些高精准流量。

---

## 核心优化策略二：着陆页(Final URLs)的精细化指派

绝大部分广告词不能简单粗暴丢到官网首页。流量必须“进对门”。

1.  **品牌词 (`Chessnut`)** -> **展示官网首页 Homepage**，供用户了解产品矩阵和品牌。
2.  **具体型号词 (`Chessnut Move`, `Evo`)** -> **直达产品详情及购买页**，缩短高意向购买链路。
3.  **功能场景泛词 (`self moving board`, `smart chess`)** -> **引流到功能介绍落地页 (Landing Page)**，通过动图与解释教育用户，再在底部设置大幅 "Buy Now" 引导下单。

---

## 核心建设一：高意向非品牌拉新词系列 (NonBrand-HighIntent)

建立名为 `Sales-Search-NonBrand-HighIntent` 的专属搜索系列。
*   **出价策略**：Max Conversions 转 tCPA。
*   **匹配方式**：词组匹配 (Phrase Match)。
*   **结构划分：**
    *   **广告组 1：AI/Smart 功能词（32+个词组）**
        主打：极速识别、AI陪练、复盘分析。引流至落地页或主推款机型页。
        词库：`"ai chess board"`, `"smart chess board"`, `"play chess against computer board"`...
    *   **广告组 2：高端礼赠词（32+个词组）**
        主打：高端质感、国际大师级礼物。引流至 Pro 版本、实木高端款机型页。
        词库：`"luxury electronic chess set"`, `"high end smart chess board"`, `"best chess gift for professionals"`...

---

## 核心建设二：“降维打击”竞品拦截系列 (Competitor Interception)

建立名为 `Sales-Search-Competitors` 的直接截流广告。
*   **合规红线**：绝不在广告文案 Headline 或 Description 中提及竞品的名字或商标。
*   **匹配方式**：精准匹配 (Exact Match) 和词组匹配混用。
*   **四个核心狙击广告组：**

### 1. 狙击 Square Off
*   **痛点打击：** 机械臂慢、噪音大。
*   **拦截词：** `[Square Off chess board]`, `"Square off alternative"`...
*   **文案侧重：** "Faster & Quieter Moves", "No Mechanical Arm Noise", "Lightning-fast, silent robotic board."

### 2. 狙击 DGT
*   **痛点打击：** 需要重重按压棋子才能识别，缺乏现代感。
*   **拦截词：** `[dgt chess board]`, `"dgt centaur"`, `"dgt alternative"`...
*   **文案侧重：** "No Pressing Required", "Instant Piece Recognition", "Highly accurate invisible sensors."

### 3. 狙击 ChessUp
*   **痛点打击：** 需按压、灯光刺眼、缺乏无感自然落子的沉浸感。
*   **拦截词：** `"chessup"`, `"chessup 2"`, `"chessup alternative"`...
*   **文案侧重：** "Invisible Piece Recognition", "Stop pressing pieces to move", "Naturally experience seamless gameplay."

### 4. 狙击 GoChess (Particula)
*   **痛点打击：** 众筹平台常年跳票，机械臂品控与噪音疑虑，发货遥遥无期。
*   **拦截词：** `"gochess"`, `"go chess board"`, `"gochess alternative"`...
*   **文案侧重：** "In Stock & Ready To Ship", "Avoid Pre-Order Delays", "Skip the wait. Get the fastest auto-moving board today."
*   **转化杀招：** 强烈建议开启 "Free Shipping" 或 "Ships in 24 Hours" 的附加信息。

---

## 日常与周期监控系统

*   本手册在 OpenClaw 内设置了双重 **每周五定时监控 (Cron Jobs)**，自动执行 API 抓取。
*   **监控目标：**
    1. 前期做了品牌词剥离的 PMax 系列的 ROAS 健康回落与重新爬升表现。
    2. 新建的高意向词与竞品词 Search 系列的展示份额(Impression Share)、点击单价、ROAS 回报及扩量建议。

# Chessnut Official 亚马逊站点 Listing 健康检查报告

**日期：** 2026-03-31  
**扫描站点：** 🇺🇸 美国站 · 🇩🇪 德国站 · 🇪🇸 西班牙站 · 🇫🇷 法国站 · 🇮🇹 意大利站

---

## 🇺🇸 美国站 (Amazon.com)

共 20 个 listing，其中 8 个 NOT_BUYABLE（不可购买）。

---

### ASIN: B0D5B7GPJX | SKU: CG100-A
**产品：** Chessnut Go 智能棋盘  
**状态：** ❌ NOT_BUYABLE（不可购买）| DISCOVERABLE（可搜索）

**问题（18 个 ERROR）：**
- `[ERROR] 100720` 几乎所有属性的语言数据无效：Title, Bullet Point, Brand Name, Manufacturer, Model Name, Material, Color, Product Description, Generic Keyword, Safety Warning, Included Components, Number of Players, Theme, Item Type Name, Target Region, Target Audience Keyword, Genre
- `[WARNING] 8115` 无效的 condition type（商品状况类型）
- ❌ 缺失 `main_image`（主图）
- ❌ 缺失 `other_image`（辅图）
- ❌ 缺失 `item_description`（商品描述）
- 0 个 Offer（无在售报价）

**根因分析：** 属性内容很可能使用了错误的语言标签（如中文内容用英文标签提交），导致 API 拒绝所有属性。同时缺少主图和报价，直接导致不可购买。

**优化建议：**
1. ⚡ **紧急：** 重新提交所有 listing 属性，确保语言标签与 marketplace 一致（en_US）
2. ⚡ **紧急：** 上传主图和辅图（至少 1 张主图 + 5 张辅图）
3. 添加 product description（2000 字以内）
4. 检查 condition type 设置（应为 `new_new`）
5. 确认 FBA/FBM 报价是否正常

---

### ASIN: B0FY6RRL76 | SKU: CM100-P
**产品：** Chessnut Move 机器人棋盘（塑料棋子版）  
**状态：** ❌ NOT_BUYABLE（不可购买）| DISCOVERABLE（可搜索）

**问题：**
- ❌ 缺失 `main_image`（主图）
- ❌ 缺失 `other_image`（辅图）
- ❌ 缺失 `item_description`（商品描述）
- ❌ 缺失 `color` 属性
- 有 1 个 B2C Offer

**优化建议：**
1. ⚡ **紧急：** 上传主图和辅图（这是导致 NOT_BUYABLE 的最可能原因）
2. 添加完整的 product description
3. 补充 color 属性

---

### ASIN: B0BMQFMLZ1 | SKU: PSFB1
**产品：** Chessnut 双折叠手机支架  
**状态：** ❌ NOT_BUYABLE（不可购买）

**问题：**
- `[WARNING] 99016` Product Description 属性出现 2 次（重复提交）

**优化建议：**
1. 检查并删除重复的 Product Description 属性
2. 确认是否有 FBA 库存（当前 FBA 库存可能为 0）

---

### ASIN: B0D4ZDB4LK | SKU: CG100-G1
**产品：** Chessnut Go 棋盘（变体）  
**状态：** ✅ BUYABLE, DISCOVERABLE

**问题：**
- ❌ Bullet Points 为 0 条（建议至少 5 条）
- ❌ 缺失 product description

**优化建议：**
1. 添加 5 条 bullet point，突出便携性、棋子识别、AI 对弈等卖点
2. 添加 product description

---

### ASIN: B0BMGBR9BW | SKU: CA-100
**产品：** Chessnut Air 电子棋盘  
**状态：** ✅ BUYABLE, DISCOVERABLE

**问题：**
- ❌ 缺失 product description

**优化建议：**
1. 添加完整的 product description，突出手工木质棋盘、LED 灯光、AI 适应性对弈等核心卖点

---

### ASIN: B0CG100 | SKU: CG100
**产品：** Chessnut Go 棋盘（主 SKU）  
**状态：** ❌ NOT_BUYABLE

**问题（14 个 ERROR）：**
- 与 CG100-A 相同的 100720 错误码，多个属性语言数据无效
- ❌ 缺失 product description

**优化建议：** 同 B0D5B7GPJX，重新用正确语言标签提交所有属性

---

### Bundle 组合装（5 个 ASIN）— 全部 NOT_BUYABLE

| ASIN | SKU | 产品 | 状态 |
|------|-----|------|------|
| B0F99JMQ4C | CG100-FULL | Chessnut Go Full Family Bundle | ❌ NOT_BUYABLE |
| B0F93ZTV4V | CE100-FULL | Chessnut Evo Ultra Full Family Bundle | ❌ NOT_BUYABLE |
| B0F93Y3RPS | CA101-FULL | Chessnut Air Plus Full Family Bundle | ❌ NOT_BUYABLE |
| B0F93XM5HR | CA100-FULL | Chessnut Air Full Family Bundle | ❌ NOT_BUYABLE |
| B0D4QH26MK | CP100-FULL | Chessnut Pro Full Family Bundle | ❌ NOT_BUYABLE |

**共同问题：** 5 个 bundle listing 均为 NOT_BUYABLE，无 API 层面的 ERROR。

**可能原因：**
1. FBA 库存为 0（bundle 需要各子 ASIN 库存都可用）
2. 父子变体关系配置问题
3. 报价未激活

**优化建议：**
1. 确认每个 bundle 的子 ASIN 在 FBA 中都有库存
2. 检查 Virtual Bundle 配置是否正确
3. 如果是 FBM bundle，确认报价已激活且有库存

---

### 其他正常 Listing（10 个 ASIN）

| ASIN | 产品 | 状态 |
|------|------|------|
| B0CWLJ98P4 | Chessnut Evo AI Chessboard | ✅ 正常 |
| B0C6XTNZKP | Chess Piece Sensor Chips Set | ✅ 正常 |
| B0GF95VLBB | Chessnut Move Premium Carrying Case | ✅ 正常 |
| B0CCVGN7RM | Chessnut Air+ Electronic Chess Set | ✅ 正常 |
| B0BRNC7CSJ | Chessnut Air Deluxe Carrying Bag | ✅ 正常 |
| B0C3W6181R | Chessnut Pro AI Electronic Chessboard | ✅ 正常 |
| B0D2HSQ6RJ | Chessnut Deluxe Carrying Bag Evo | ✅ 正常 |
| B0C6XR4TM1 | Chessnut Deluxe Carrying Bag Pro | ✅ 正常 |
| B0D4VFLKDS | Chessnut Go（德国标题版） | ✅ 正常 |
| B0C6XRLFXY | Chessnut Dual Folding Phone Stand | ✅ 正常 |

---

## 🇩🇪 德国站 (Amazon.de)

通过 FBA 库存 API 发现 15+ 个活跃 ASIN。因 EU 账号使用独立 Seller ID，无法直接获取 listing issues API，以下基于 catalog API 和库存数据分析。

---

### ASIN: B0D4ZDB4LK
**标题（未本地化）：** Chessnut Go Ultimate Portable Travel Electronic Chessboard with Full P...  
**问题：** ⚠️ 德国站使用英文标题，未翻译为德语

**优化建议：**
1. 将标题翻译为德语（如 "Chessnut Go Ultimate Tragbares elektronisches Schachbrett mit vollständiger Figurenerkennung"）
2. 确保 bullet points 和 description 也是德语

---

### ASIN: B0BMGBR9BW (Chessnut Air)
**问题：** ⚠️ FBA 库存记录显示同一 ASIN 有 4 条重复库存条目（518, 1, 0, 518）

**可能原因：** 多个 FBA shipment 导致库存分散

**优化建议：**
1. 考虑合并 FBA 库存以简化管理
2. 确认库存数字准确性

---

### ASIN: B0C6XRLFXY (Chessnut 手机支架)
**问题：** ⚠️ FBA 库存有 0 库存的条目和 127 的条目同时存在

**优化建议：** 检查库存是否需要补充

---

### 其他德国站 ASIN 总览

| ASIN | 产品 | FBA 库存 | 备注 |
|------|------|---------|------|
| B0CWLJ98P4 | Chessnut Evo | 309 | ✅ |
| B0BMGBR9BW | Chessnut Air | 518 | ⚠️ 重复库存条目 |
| B0CCVGN7RM | Chessnut Air+ | 158 | ✅ |
| B0C3W6181R | Chessnut Pro | 65 | ✅ |
| B0D4ZDB4LK | Chessnut Go | 262 | ⚠️ 英文标题未本地化 |
| B0D4VFLKDS | Chessnut Go（本地化版） | 305 | ✅ |
| B0FY6RRL76 | Chessnut Move | 136 | ✅ |
| B0BRNC7CSJ | Air 棋盘包 | 94 | ✅ |
| B0C6XR4TM1 | Pro 棋盘包 | 106 | ✅ |
| B0D2HSQ6RJ | Evo 棋盘包 | 206 | ✅ |
| B0GF95VLBB | Move Premium 包 | 95 | ✅ |
| B0C6XTNZKP | 棋子传感器 | 0 | ⚠️ 缺库存 |
| B0C6XRLFXY | 手机支架 | 127 | ⚠️ 有 0 库存条目 |

---

## 🇪🇸 西班牙站 (Amazon.es)

库存与德国站相同（共享 EU FBA），产品标题已本地化为西班牙语。

### 主要问题

| ASIN | 问题 |
|------|------|
| B0D4ZDB4LK | ⚠️ 英文标题未本地化（同德国站问题） |
| B0C6XTNZKP | ⚠️ 库存为 0 |
| B0BMGBR9BW | ⚠️ 重复库存条目 |

**优化建议：**
1. 将 B0D4ZDB4LK 标题改为西班牙语
2. 补充 B0C6XTNZKP 库存或考虑暂时下架
3. 其余 listing 标题已正确本地化，状态良好

---

## 🇫🇷 法国站 (Amazon.fr)

库存与德国站相同（共享 EU FBA），产品标题已本地化为法语。

### 主要问题

| ASIN | 问题 |
|------|------|
| B0D4ZDB4LK | ⚠️ 英文标题未本地化（同上） |
| B0C6XTNZKP | ⚠️ 库存为 0 |
| B0BMGBR9BW | ⚠️ 重复库存条目 |

**优化建议：**
1. 将 B0D4ZDB4LK 标题改为法语
2. 其他 listing 标题已正确本地化

---

## 🇮🇹 意大利站 (Amazon.it)

库存与德国站相同（共享 EU FBA），产品标题已本地化为意大利语。

### 主要问题

| ASIN | 问题 |
|------|------|
| B0D4ZDB4LK | ⚠️ 英文标题未本地化（同上） |
| B0C6XTNZKP | ⚠️ 库存为 0 |
| B0BMGBR9BW | ⚠️ 重复库存条目 |

**优化建议：**
1. 将 B0D4ZDB4LK 标题改为意大利语
2. 其他 listing 标题已正确本地化

---

## 📊 总结与优先级

### 🔴 紧急（影响销售）

| 优先级 | 站点 | ASIN | 问题 | 动作 |
|--------|------|------|------|------|
| P0 | US | B0D5B7GPJX | 18 个 ERROR，无图，不可购买 | 重新提交所有属性（英文），上传图片 |
| P0 | US | B0CG100 | 14 个 ERROR，不可购买 | 同上 |
| P0 | US | B0FY6RRL76 | 无主图，不可购买 | 上传产品图片 |
| P1 | US | 5 个 Bundle ASIN | 全部不可购买 | 检查 Bundle 配置和库存 |

### 🟡 重要（影响转化）

| 优先级 | 站点 | ASIN | 问题 | 动作 |
|--------|------|------|------|------|
| P2 | DE/ES/FR/IT | B0D4ZDB4LK | 英文标题未本地化 | 为各站点翻译标题 |
| P2 | US | B0D4ZDB4LK | 无 bullet points，无描述 | 添加 5 条 bullet + description |
| P2 | US | B0BMGBR9BW | 无 product description | 添加描述 |
| P2 | US | B0BMQFMLZ1 | 重复 Product Description | 删除重复项 |

### 🟢 建议优化

| 优先级 | 站点 | 问题 | 动作 |
|--------|------|------|------|
| P3 | EU 全站 | B0C6XTNZKP 库存为 0 | 补货或暂时下架 |
| P3 | EU 全站 | B0BMGBR9BW 重复库存 | 合并 FBA 库存 |
| P3 | 所有站点 | Chessnut Air（CA-100）无描述 | 添加 product description |

---

*报告由 SP-API 数据生成，EU 站点因独立 Seller ID 限制，部分 listing issues 数据不可获取。*

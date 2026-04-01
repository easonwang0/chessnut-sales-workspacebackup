# Google Ads 指标术语表

## 核心指标

### Impressions (展示次数)
- **定义**: 广告在搜索结果页或展示网络中展示的次数
- **字段**: `metrics.impressions`
- **重要性**: 高 - 基础曝光指标

### Clicks (点击次数)
- **定义**: 用户点击广告的次数
- **字段**: `metrics.clicks`
- **重要性**: 高 - 衡量广告吸引力

### Cost (花费)
- **定义**: 广告花费的总金额（以微单位计）
- **字段**: `metrics.cost_micros`
- **转换**: `cost_micros / 1,000,000` = 美元金额
- **重要性**: 高 - 成本控制指标

### Conversions (转化)
- **定义**: 完成预期操作（如购买、注册）的次数
- **字段**: `metrics.conversions`
- **重要性**: 高 - 业务目标达成指标

---

## 计算指标

### CTR (Click-Through Rate - 点击率)
- **定义**: 点击次数 / 展示次数
- **公式**: `clicks / impressions * 100`
- **字段**: `metrics.ctr`
- **单位**: 百分比 (%)
- **良好水平**: 搜索广告 > 2%，展示广告 > 0.5%

### CPC (Cost Per Click - 每次点击成本)
- **定义**: 总花费 / 点击次数
- **公式**: `cost_micros / clicks / 1,000,000`
- **字段**: `metrics.average_cpc`
- **单位**: 美元
- **影响因素**: 质量分、竞争程度、出价策略

### CPM (Cost Per Mille - 每千次展示成本)
- **定义**: 每 1000 次展示的成本
- **公式**: `(cost_micros / impressions) * 1000 / 1,000,000`
- **字段**: `metrics.average_cpm`
- **单位**: 美元
- **用途**: 品牌广告预算规划

### CPA (Cost Per Acquisition/Action - 每次转化成本)
- **定义**: 总花费 / 转化次数
- **公式**: `cost_micros / conversions / 1,000,000`
- **字段**: `metrics.cost_per_conversion`
- **单位**: 美元
- **目标**: 低于目标 CPA

### ROAS (Return On Ad Spend - 广告支出回报率)
- **定义**: 广告带来的收入 / 广告花费
- **公式**: `转化价值 / cost`
- **字段**: `metrics.encapsulated_aggregator` (或自定义)
- **目标**: > 400% (4:1 回报)
- **重要性**: 高 - 投资回报指标

### Conversion Rate (转化率)
- **定义**: 转化次数 / 点击次数
- **公式**: `conversions / clicks * 100`
- **字段**: `metrics.conversion_rate`
- **单位**: 百分比 (%)
- **良好水平**: 取决于行业和转化类型

---

## 质量指标

### Quality Score (质量得分)
- **定义**: Google 对广告相关性的评分 (1-10)
- **字段**: `metrics.quality_score`
- **影响因素**:
  - 预期点击率 (CTR)
  - 广告相关性
  - 着陆页体验
- **重要性**: 高 - 影响广告排名和 CPC

### Impression Share (展示份额)
- **定义**: 广告获得的展示次数 / 有资格获得的展示次数
- **字段**: `metrics.impression_share`
- **单位**: 百分比 (%)
- **含义**: 市场份额指标

### Search Impression Share
- **定义**: 在搜索网络中获得的展示份额
- **字段**: `metrics.search_impression_share`

### Search Lost IS (Rank)
- **定义**: 因广告排名低而失去的展示份额
- **字段**: `metrics.search_lost_impression_share_due_to_rank`

---

## 高级指标

### View-Through Conversions (浏览后转化)
- **定义**: 用户看到广告后未点击但后来转化的次数
- **字段**: `metrics.view_through_conversions`
- **用途**: 品牌广告效果评估

### All Conversions
- **定义**: 所有类型的转化（包括浏览后转化）
- **字段**: `metrics.all_conversions`

### Cost Per All Conversions
- **定义**: 每次所有类型转化的成本
- **字段**: `metrics.cost_per_all_conversions`

### Cross-Device Conversions (跨设备转化)
- **定义**: 用户在不同设备上完成的转化
- **字段**: `metrics.cross_device_conversions`

---

## 指标之间的关系

```
展示次数 (Impressions)
    ↓
点击次数 (Clicks) = Impressions × CTR
    ↓
花费 (Cost) = Clicks × CPC
    ↓
转化 (Conversions) = Clicks × Conversion Rate
    ↓
CPA = Cost / Conversions
ROAS = 转化价值 / Cost
```

## 行业基准参考

| 行业 | 平均 CTR | 平均 CPC | 平均 CPA |
|------|----------|----------|----------|
| B2B | 2.5% | $3-5 | $50-100 |
| 电子商务 | 1.5% | $1-2 | $20-50 |
| 金融服务 | 2.8% | $5-10 | $80-150 |
| 健康医疗 | 2.2% | $3-7 | $60-120 |
| 教育 | 2.0% | $4-8 | $40-90 |

**注意**: 这些只是参考值，实际表现因具体情况而异。

## 常用指标组合

### 效果评估
- CTR + CPC + 转化率 + CPA

### 预算规划
- 展示份额 + CPM + 预期转化

### 竞争分析
- 展示份额 + 排名 + 质量得分

### ROI 分析
- ROAS + 转化价值 + CPA

---

## 相关术语

- **Match Type (匹配类型)**: 关键词的匹配方式（广泛、词组、完全等）
- **Ad Rank (广告排名)**: 决定广告展示位置的综合分数
- **Bid (出价)**: 愿意为每次点击支付的最高金额
- **Budget (预算)**: 每日或总广告预算
- **Extension (附加信息)**: 附加链接、电话号码等广告增强功能
# Google Ads API 使用指南

## 概述

本文档介绍 Google Ads API 的核心概念和常用操作，帮助你更好地理解和使用本 Skill。

## API 版本

当前使用 Google Ads API v15，示例代码基于此版本。

## 核心概念

### 客户层级结构

```
MCC (My Client Center)
├── 客户账户 1
│   ├── 广告系列 1
│   │   ├── 广告组 1
│   │   │   ├── 广告
│   │   │   └── 关键词
│   │   └── 广告组 2
│   └── 广告系列 2
└── 客户账户 2
```

### 关键资源

| 资源 | 描述 | 示例查询 |
|------|------|----------|
| Customer | 客户账户 | 账户基本信息和设置 |
| Campaign | 广告系列 | 广告系列列表和状态 |
| AdGroup | 广告组 | 广告组详情和出价 |
| Ad | 广告 | 广告创意和属性 |
| Keyword | 关键词 | 关键词匹配和质量分 |
| Metrics | 指标 | 展示、点击、花费等 |

## 常用指标

### 核心指标

| 指标 | 字段 | 描述 |
|------|------|------|
| 展示次数 | metrics.impressions | 广告展示次数 |
| 点击次数 | metrics.clicks | 广告点击次数 |
| 花费 | metrics.cost_micros | 消费金额（微单位） |
| 转化 | metrics.conversions | 完成转化的次数 |

### 计算指标

| 指标 | 计算方式 | 描述 |
|------|----------|------|
| CTR | clicks / impressions * 100 | 点击率 |
| CPC | cost_micros / clicks / 1,000,000 | 每次点击成本 |
| CPA | cost_micros / conversions / 1,000,000 | 每次转化成本 |
| ROAS | 转化价值 / cost | 广告支出回报率 |

## 常用查询示例

### 1. 获取账户概览

```sql
SELECT
    customer.id,
    customer.descriptive_name,
    metrics.impressions,
    metrics.clicks,
    metrics.cost_micros,
    metrics.conversions,
    metrics.ctr,
    metrics.average_cpc
FROM customer
WHERE segments.date BETWEEN '2024-01-01' AND '2024-01-31'
```

### 2. 获取广告系列列表

```sql
SELECT
    campaign.id,
    campaign.name,
    campaign.status,
    metrics.impressions,
    metrics.clicks,
    metrics.cost_micros
FROM campaign
WHERE campaign.status = 'ENABLED'
ORDER BY metrics.cost DESC
```

### 3. 获取关键词表现

```sql
SELECT
    keyword_view.keyword,
    metrics.impressions,
    metrics.clicks,
    metrics.cost_micros,
    metrics.ctr,
    metrics.average_cpc
FROM keyword_view
WHERE segments.date BETWEEN '2024-01-01' AND '2024-01-31'
ORDER BY metrics.clicks DESC
LIMIT 100
```

### 4. 获取每日趋势

```sql
SELECT
    segments.date,
    metrics.impressions,
    metrics.clicks,
    metrics.cost_micros
FROM campaign
WHERE segments.date BETWEEN '2024-01-01' AND '2024-01-31'
ORDER BY segments.date ASC
```

## 日期格式

Google Ads API 使用 `YYYY-MM-DD` 格式：

```python
from datetime import datetime, timedelta

# 过去 30 天
end_date = datetime.now()
start_date = end_date - timedelta(days=30)

print(f"起始日期: {start_date.strftime('%Y-%m-%d')}")
print(f"结束日期: {end_date.strftime('%Y-%m-%d')}")
```

## 错误处理

### 常见错误代码

| 代码 | 含义 | 解决方案 |
|------|------|----------|
| 401 | 未认证 | 检查刷新令牌 |
| 403 | 无权限 | 验证 API 访问权限 |
| 429 | 超出配额 | 降低请求频率 |
| 10 | 资源不存在 | 检查资源 ID |

### 错误处理示例

```python
from google.ads.googleads.errors import GoogleAdsException

try:
    # API 调用
    results = client.search(query)
except GoogleAdsException as e:
    for error in e.failure.errors:
        print(f"错误: {error.message}")
        print(f"路径: {list(error.location.path_elements)}")
```

## 性能优化

### 1. 使用批量查询

```python
# 避免逐行查询
for customer_id in customer_ids:
    query = f"SELECT * FROM campaign WHERE customer.id = {customer_id}"
    # 不好：每条记录一次 API 调用

# 使用批量查询
query = """
    SELECT campaign.id, campaign.name
    FROM campaign
    WHERE campaign.id IN (123, 456, 789)
"""
# 好：一次查询获取多条记录
```

### 2. 限制返回字段

```sql
-- 只选择需要的字段
SELECT campaign.id, campaign.name, metrics.cost
FROM campaign
```

### 3. 使用日期分区

```sql
-- 限定日期范围
WHERE segments.date BETWEEN '2024-01-01' AND '2024-01-31'
```

### 4. 缓存数据

```python
import json
from pathlib import Path

def get_cached_data(cache_file, expire_seconds=3600):
    path = Path(cache_file)
    if path.exists() and (time.time() - path.stat().st_mtime) < expire_seconds:
        with open(path) as f:
            return json.load(f)
    return None
```

## 最佳实践

### 1. 错误重试

```python
import time

def retry_on_failure(func, max_retries=3, delay=1):
    for i in range(max_retries):
        try:
            return func()
        except Exception as e:
            if i == max_retries - 1:
                raise
            time.sleep(delay * (2 ** i))  # 指数退避
```

### 2. 日志记录

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('google-ads')

logger.info("开始查询广告系列")
# API 调用
logger.info(f"查询完成，获取 {len(results)} 条记录")
```

### 3. 类型转换

```python
# 微单位转换
cost_dollars = cost_micros / 1_000_000
cpc_dollars = average_cpc / 1_000_000

# 百分比转换
ctr_percent = ctr * 100
```

### 4. 进度显示

```python
from tqdm import tqdm

for campaign in tqdm(campaigns, desc="分析广告系列"):
    # 处理每个广告系列
    pass
```

## 相关资源

- [官方文档](https://developers.google.com/google-ads/api/docs/start)
- [API 参考](https://developers.google.com/google-ads/api/fields/v15/overview)
- [查询语言](https://developers.google.com/google-ads/api/docs/query/overview)
- [示例代码](https://github.com/googleads/google-ads-python/tree/main/examples)
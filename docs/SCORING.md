# 排序与评测

分数是各特征与当前配置权重的乘积之和，限制在 0 到 1。它用于同批排序，不能解释为相关概率。权重读取自 [scoring.yml](../configs/scoring.yml)，每套策略之和必须为 1。

## 自动周报怎样打分

| 特征 | 默认权重 | 计算依据 |
| --- | ---: | --- |
| 主题相关性 | 22% | 每个主题增加 0.25，基础分上限 0.8，兴趣命中额外增加 0.2。特定负面标记可扣分 |
| 质量 | 20% | 元数据完整性与来源特征，例如官方发布标记。该项不验证内容真实性 |
| 动量 | 16% | 同一主题当前快照相对历史快照的正增长率，翻倍封顶。多主题取最大值 |
| 跨源关联 | 16% | 同主题出现的来源类别数。类别越多分数越高，不代表相互印证 |
| 时效 | 10% | 优先使用发布时间，否则用采集时间。默认半衰期 30 天 |
| 新颖性 | 8% | 历史 ID 或链接命中为 0，仅指纹命中为 0.1，首次出现为 1 |
| 热度 | 4% | 按来源使用星标、讨论热度等信号 |
| 个人相关性 | 4% | 与个人兴趣配置的匹配程度 |

主题提取按英文词边界匹配，支持空格、下划线和连字符连接的短语。复数需要显式配置。原始标签会保留，因此更新规则后应重新采集才能去除旧版误标。

## 趋势的统计口径

默认只统计本批最近 30 天内的条目。以 UTC 日期为准，从距今 30 至 59 天的历史记录中选距今最近的一次快照。快照可能包含相同条目，不能逐日累加。历史数量为 0 或没有可比记录时，排序动量贡献为 0。趋势报告另有结合来源和数量的描述性指标，排序只取增长，避免重复奖励跨源出现。

增长衡量本次采集覆盖的条目数变化。更换来源、调整上限或部分来源失败都会影响这个数。历史快照可能混有旧版生态雷达记录。新版本自动任务只有正式周报写入趋势历史。手动调用趋势命令仍可更新历史。

## 如何核查

在 `data/state/latest_items.jsonl` 中查找条目，使用 `scores.weights` 和 `scores.breakdowns` 复核贡献。周报展示贡献最大的一项。旧快照没有权重时沿用原始分项解释。

完整分析使用 `python scripts/run_weekly.py --no-email`。单独的 `airi rank` 侧重条目评分，未提供历史动量时该项为 0。默认 intelligence 兼顾主题与来源，personal 提高兴趣权重，item_baseline 关闭动量和跨源加分。

证据覆盖率按有引用的趋势断言数除以趋势断言数。同一断言引用多项只算一次，没有断言时显示 N/A。默认样例标签只适合验证评测流程，无法用来证明真实排序质量。

## CLI

Use the default profile:

```bash
airi rank --top 10
```

Override the profile explicitly:

```bash
airi rank --profile item_baseline --top 5
airi rank --profile intelligence --top 5
airi rank --profile personal --top 5
```

Invalid profile names fail clearly.

## Ranking

`ItemRanker` sorts by:

1. `final_score` descending
2. `quality` descending
3. `freshness` descending
4. newer `published_at` / `fetched_at`
5. title

This makes ranking deterministic and stable.

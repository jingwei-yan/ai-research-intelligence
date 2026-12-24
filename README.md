# AI Research Intelligence

**简体中文** · [English](README.en.md)

[![CI](https://github.com/jingwei-yan/ai-research-intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/jingwei-yan/ai-research-intelligence/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

## 项目定位

AIRI 把论文、开源项目、技术博客和社区讨论整理成一份可追溯的 AI 技术周报。按研究兴趣调整关键词和排序权重，正文先列出三条推荐，再按类别浏览其余内容。评分与证据收在文末。

需要定期跟踪一个领域、积累历史记录时，使用本仓库的周报流程。另有独立维护的 AIRI Skill，供 Agent 按需检索单个主题。它复用采集和排序逻辑，默认不保留检索历史。

**同一批 40 条内容，两种阅读方式**

- [自动生成的周报](docs/examples/weekly-auto.md)保留来源原文和简介，可直接查看程序的实际输出。
- [中文编辑样刊](docs/examples/weekly-edited.md)在自动结果上改写标题、补充导读并按主题分组。中文编辑未接入自动流程。

[浏览历史周报](data/reports/weekly/) · [系统架构](docs/ARCHITECTURE.md) · [部署指南](docs/DEPLOYMENT.md)

### 一条推荐如何产生

以[历史周报](data/reports/weekly/2026-12-21.md)中的 [Staying in the loop](https://openai.com/index/human-oversight-of-ai-research) 为例，使用当前规则重新提取主题。

| 处理阶段 | 结果 |
| --- | --- |
| 识别主题 | AI 智能体、研究自动化。摘要中的 identify 不触发 IDE |
| 计算贡献 | 默认策略下，来源质量分 0.95 × 权重 0.20 = 0.190 |
| 检查历史 | 首次出现贡献 0.080，同一链接再次出现贡献 0 |
| 查看证据 | 快照中的 scores.breakdowns 记录分项依据，scores.weights 保存本次权重 |

[完整评分规则](docs/SCORING.md) · [回归用例](tests/test_quality_regressions.py)

## 快速开始

在仓库根目录运行以下命令。需要 Python 3.10+，本地生成报告无需配置邮箱或模型密钥。

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
airi config validate
python scripts/run_weekly.py --no-email
```

打开 [data/reports/weekly/](data/reports/weekly/) 下当天的 Markdown 文件，查看高分条目、趋势、跨来源主题和论文与代码仓库的候选关联。文件名使用 UTC 日期。

**离线预览**可以在安装后运行 `python scripts/run_weekly.py --dry-run --no-email`。它复用本地快照，跳过外部采集和邮件，只写入报告，不改变采集快照、已见条目和趋势历史。预览写入 `data/reports/preview/weekly/`，保留正式报告。

## 选择关注内容

| 想调整的内容 | 配置文件 |
| --- | --- |
| 信息源、查询条件和时间窗口 | [sources.yml](configs/sources.yml) |
| 主题关键词和负面主题标记 | [topics.yml](configs/topics.yml) |
| 排序权重、提醒阈值和报告条数 | [scoring.yml](configs/scoring.yml) |
| 个人兴趣和关注对象 | 复制 [profile.example.yml](configs/profile.example.yml) 和 [watchlists.example.yml](configs/watchlists.example.yml)，将文件名中的 example 改成 local |

默认采集 arXiv、GitHub、Hacker News 和公司博客。OpenReview 与 Devpost 可选。系统读取公开元数据，使用规则提取主题、去重和评分，无需常驻服务或数据库。跨源信号表示同一主题在多个来源出现，论文与仓库的关联仍需人工核实。

自动任务按每个来源的 `max_results` 和全局 `max_items_per_source` 中较小的值采集。修改后运行 `airi config validate`。本地配置文件会整体替换对应的示例文件。

## 运行与排查

| 任务 | 命令 |
| --- | --- |
| 只采集，每个已启用来源最多 10 条 | `airi fetch all --limit-per-source 10` |
| 从已有数据生成周报并更新已见条目记录 | `python scripts/run_weekly.py --skip-fetch --no-email` |
| 采集开发者生态动态 | `python scripts/run_ecosystem.py --no-email` |
| 从最近一次快照检查提醒 | `python scripts/run_alerts.py --no-email` |

报告缺少某个来源时，先查看 `data/state/source_health.json` 中各来源的原始条数、标准化条数和错误记录。采集会替换当前快照，单独执行某一来源的采集命令也会覆盖此前的多源结果。

## GitHub Actions 自动化

[GitHub Actions](.github/workflows/) 可定时生成报告。启用邮件前，请按[部署指南](docs/DEPLOYMENT.md)配置 SMTP 密钥和收件人。

## 隐私边界

自动任务可将报告及状态提交到仓库，公开前请检查其中的个人兴趣和订阅信息。[隐私说明](docs/PRIVACY.md)

## 开发

```bash
python -m pip install -e '.[dev]'
make check
```

[采集接口](docs/CONNECTORS.md) · [评分规则](docs/SCORING.md) · [MIT 许可证](LICENSE)

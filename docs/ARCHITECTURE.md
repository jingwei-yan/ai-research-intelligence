# 系统架构

周报与生态雷达共享同一条采集流水线。每次任务先选定来源，再合并全部采集结果，一次写入本轮快照。提醒与评测直接读取最近一次快照。

```mermaid
flowchart TD
  W[周报] --> F[选择已启用的来源]
  E[生态雷达] --> F
  F --> C[逐源采集与标准化]
  C --> S[合并快照]
  C --> H[各来源健康记录]
  S --> P[主题与实体抽取、去重、评分]
  P --> T[计算跨源分数并重新排序]
  T --> R[Markdown 报告]
  R --> D[保存正式批次与趋势]
  R --> M[可选邮件投递]
```

## 运行边界

- `src/airi/pipeline/sources.py` 负责按配置创建连接器。生态雷达先按来源白名单筛选。
- `FetchPipeline.run` 合并条目并记录各来源错误。部分来源失败时保留其余结果。自动采集遇到错误且没有任何条目时终止后续报告生成。
- `scripts/_automation.py` 解析运行参数，`pipeline/jobs.py` 决定采集范围与状态写入时机，`delivery/report.py` 处理邮件预览与投递。
- `pipeline/analysis.py` 在内存中完成去重与评分。先查询历史，再计算新颖性和跨源分数，最后按更新后的总分排序。
- `pipeline/reports.py` 用同一批数据生成报告。正式周报和生态雷达写出后才更新快照，只有正式周报更新趋势与已见记录。预览单独写入 preview 目录。
- 采集诊断记录最近一次尝试。失败时诊断可能比快照新。每个文件独立原子替换，多个文件之间没有事务保证。
- `data/state/latest_items.jsonl` 只保留最近一批数据。多次独立采集会相互覆盖，历史报告保存在 `data/reports/`。

## Config Layer

配置层负责在流水线执行前定义系统边界：

- `sources.yml` 定义公开来源及默认启用状态。
- `topics.yml` 定义主要研究主题和负面主题。
- `scoring.yml` 定义评分所需的权重、阈值和数量限制。
- `profile.example.yml`、`email.example.yml`、`watchlists.example.yml` 提供可复制的本地配置模板。
- `profile.local.yml`、`email.local.yml`、`watchlists.local.yml` 是可选本地覆盖文件，不属于公开配置。

配置层的职责是“加载与验证”，不是“执行业务逻辑”。因此它不会抓取外部数据、调用 API、计算排名、发送邮件或写入数据库。

## Deterministic Loading

`airi.config.loader` 以固定文件名从 `configs/` 加载 YAML，并用 Pydantic schema 验证。可选本地覆盖文件只在存在时使用；不存在时自动回退到 `.example.yml`，因此本地开发和 CI 都能得到确定性行为。

## Data Contract Layer

The internal model layer lives under `src/airi/models/`. This layer defines the contracts that later connectors, normalizers, scorers, trend detectors, and report generators must exchange.

Design goals:

- **Traceability**：`IntelligenceItem` embeds `SourceMetadata`, so every normalized item keeps the original source, URL, connector name, connector version, fetch timestamp, and raw payload hash.
- **Evidence-grounded reporting**：`EvidenceRef` lets `TrendClaim` and report sections point back to specific evidence items instead of making unsupported claims.
- **Explainable ranking**：`ScoreBundle` stores dimension-level scores, while `ScoreBreakdown` records human-readable reasons and related evidence item IDs.
- **Extraction auditability**：`ExtractionMetadata` records extraction method, extractor name, extractor version, timestamp, and optional confidence for topics/entities/keywords.
- **Modular source signals**：`SignalBundle` separates common, paper, GitHub, community, hackathon, and company signals so new source families can be added without changing every item contract.

This layer deliberately does not implement fetching, normalization algorithms, ranking logic, LLM calls, persistence, email, or dashboard behavior. It only defines validated data shapes.

## Storage Layer

JSON and JSONL storage lives under `src/airi/storage/`. It is designed for personal use and GitHub Actions without requiring SQLite, Postgres, a vector database, or any server process.

Storage responsibilities:

- `StoragePaths` defines public and private data directories.
- `JSONStore` reads and writes pretty JSON with atomic replace to reduce the chance of corrupted state files.
- `JSONLStore` reads, writes, appends, and iterates JSONL records for item lists.
- `StateStore` wraps public state files such as `seen_items.json`, `topic_timeseries.json`, `source_health.json`, `last_run.json`, and `latest_items.jsonl`.
- `CacheStore` wraps private cache files under `data/cache/<namespace>/<safe_key>.json` and sanitizes keys to prevent path traversal.

Public directories are `data/state`, `data/reports`, and `data/sample`. Private/gitignored directories are `data/cache` and `data/raw`. The storage interfaces are intentionally small so they can later be migrated to SQLite or another backend without changing higher-level pipeline contracts.

This layer does not fetch external data, call APIs, score items, detect trends, call LLMs, send email, or power a dashboard.

## Normalization Layer

Normalization utilities live under `src/airi/normalize/`. Future connectors should call this layer instead of implementing ad hoc cleanup inside each source adapter.

Responsibilities:

- `text.py` normalizes whitespace, line structure, matching text, and compact snippets.
- `url.py` strips tracking parameters and canonicalizes generic, arXiv, and GitHub URLs.
- `fingerprint.py` creates deterministic SHA-256 hashes for content, payloads, and stable multi-part keys.
- `slug.py` creates safe slugs and cache keys for file-based storage.

Canonical URLs are expected to feed future dedupe and stable ID generation. Fingerprints are expected to support `seen_items`, cache invalidation, and novelty detection. Safe slugs/cache keys protect file storage from path traversal and unsafe filenames.

This layer does not fetch source data, rank items, detect trends, call LLMs, generate reports, send email, or write to a database.

## Connector Layer And Fetch Pipeline

The pipeline uses connector contracts under `src/airi/connectors/` and a sequential fetch pipeline under `src/airi/pipeline/`.

Connector contract:

- `fetch_raw()` returns raw source payloads as `RawSourceItem` objects.
- `normalize()` converts one `RawSourceItem` into one `IntelligenceItem`.
- `fetch_and_normalize()` wraps the two phases, records `ConnectorResult`, and isolates item-level normalization errors.

The fetch pipeline runs connectors sequentially for now, aggregates normalized items, records source health, and optionally writes small JSON/JSONL state files through `StateStore`:

- `latest_items.jsonl`
- `source_health.json`
- `last_run.json`

Failure behavior is source-isolated by default: one connector error does not stop the whole run. Strict mode exists for CI/debugging and raises when any connector reports errors.

`FakeConnector` supplies deterministic offline fixtures for pipeline tests.

## First Real Source Connector: arXiv

`ArxivConnector` uses the public arXiv Atom API for metadata-only fetching and does not download PDFs.

The connector is config-driven through `configs/sources.yml`:

- `queries`
- `categories`
- `max_results`
- `freshness_days`
- `enabled`

Fetched Atom entries become `RawSourceItem` objects, then normalize into `IntelligenceItem` contracts with source metadata, paper signals, payload hashes, content fingerprints, canonical arXiv abs URLs, authors, categories, and published timestamps.

The connector remains low-cost by keeping small limits, sorting by submitted date, using a polite User-Agent, and sleeping briefly between multiple query requests. It is intentionally defensive: malformed entries are skipped and connector-level errors are isolated by the base fetch pipeline.

## Repository Metadata Source: GitHub

`GitHubConnector` uses GitHub Search Repositories API and deliberately avoids cloning repositories, fetching file trees, downloading archives, or reading repository contents.

The connector is config-driven through `configs/sources.yml`:

- `queries`
- `min_stars`
- `max_results`
- `freshness_days`
- `enabled`

Repository records become `RawSourceItem` objects, then normalize into `IntelligenceItem` contracts with canonical repo URLs, GitHub signals, source metadata, payload hashes, content fingerprints, topics/language keywords, owner organization, and repository full name.

The design remains low-cost and GitHub Actions friendly: small search limits, optional `GH_TOKEN`/`GITHUB_TOKEN`, metadata-only records, and source-isolated pipeline errors.

## Ecosystem Signal Sources: Hacker News And Company RSS

`HackerNewsConnector` captures community attention around AI agents, coding agents, LLM infrastructure, protocols, and developer tools. It reads official Hacker News Firebase API story metadata only. It does not crawl comments or scrape linked pages.

`CompanyBlogsConnector` captures official company and lab movement from configured RSS/Atom feeds. It reads feed entry metadata only and does not scrape full article pages.

Both connectors are config-driven, low-cost, and source-isolated by the fetch pipeline. Their outputs feed the same `RawSourceItem` and `IntelligenceItem` contracts as arXiv and GitHub, preserving payload hashes, source metadata, canonical URLs, source-specific signals, and content fingerprints.

## Research Review And Opportunity Sources

`OpenReviewConnector` adds public research-review metadata from configurable venues and query terms. It is defensive because OpenReview content schemas differ across venues, and it never downloads PDFs.

`DevpostConnector` adds hackathon/opportunity metadata from configured listing URLs. It is intentionally best-effort and disabled by default because Devpost page structure may change. It does not aggressively crawl or scrape unrelated pages.

Both connectors plug into the same `BaseConnector` and `FetchPipeline` contracts, preserving source health, raw payload hashes, source metadata, canonical URLs, and normalized `IntelligenceItem` outputs.

## Intelligence Layer

Components:

- `DedupeEngine` removes duplicate `IntelligenceItem` objects using exact IDs, canonical URLs, source-specific keys, content fingerprints, and conservative near-title matching.
- `NoveltyTracker` reads and updates `seen_items.json` through `StateStore`, separating read-only novelty computation from explicit state updates.
- `TopicExtractor` uses configured topic keywords from `configs/topics.yml` and records `ExtractionMetadata` with method `RULE`.
- `EntityExtractor` uses built-in known entities plus optional watchlists and records `ExtractionMetadata` with method `RULE`.

This layer is deterministic and intentionally does not use LLMs, embeddings, vector databases, ranking models, trend detection, paper-repo linking, or cross-source correlation.

Dedupe preserves evidence by returning duplicate groups with representative IDs, removed duplicate IDs, reasons, and confidence scores. Topic/entity extraction preserves existing item fields and appends extracted values rather than deleting prior metadata.

## Ranking Layer

Components:

- `ItemScorer` computes `ScoreBundle` values for each `IntelligenceItem`.
- `ItemRanker` scores missing items and sorts by final score with stable tie-breakers.
- `explanations.py` renders plain text score explanations and compact top-item summaries.

The scoring layer is config-driven through `configs/scoring.yml` and explainable through `ScoreBreakdown` records. It does not call LLMs, use embeddings, query external APIs, or use a database.

自动任务按主题快照增长计算动量，再根据跨来源类别数更新总分，最后统一排序。参见[评分规则](SCORING.md)。

## Trend And Cross-Source Intelligence

Three components analyze relationships between items.

- `TrendEngine` builds `TopicTrend` and `TrendClaim` objects from recent `IntelligenceItem` records and stored `topic_timeseries.json` history.
- `CrossSourceAnalyzer` identifies when a topic spans multiple ecosystem categories such as papers, repos, community discussion, company updates, and hackathons.
- `PaperRepoLinker` produces heuristic paper-repo candidates without fetching README files, source code, PDFs, or external APIs.

This layer is evidence-grounded. Every non-noise `TrendClaim` includes `EvidenceRef` records pointing back to representative items. The trend engine stores simple daily topic counts so future reports can be generated incrementally without a database.

The layer remains deterministic and low-cost: no LLM calls, no embeddings, no vector database, no graph database, and no external network access are required.

## Report Layer

The report layer sits after fetch, normalization, intelligence extraction, scoring/ranking, trend analysis, cross-source correlation, and paper-repo linking. It does not fetch data itself and does not call external APIs.

Report generators:

- `WeeklyReportGenerator` creates a full research intelligence weekly report.
- `EcosystemReportGenerator` creates a shorter ecosystem-focused report.
- `AlertsReportGenerator` creates high-signal alerts from score thresholds, strong cross-source signals, and upcoming hackathon deadlines.
- `MarkdownReportRenderer` provides deterministic markdown helpers and safe text formatting.

Reports are written as markdown files under `data/reports/<type>/` by default. Email delivery, GitHub Actions schedules, evals, LLM summarization, databases, vector databases, graph databases, and dashboards remain out of scope.

## Delivery Layer

`src/airi/delivery/` handles plain-text email. SMTP credentials are read only from environment variables or GitHub Secrets. The delivery layer supports preview mode, writes `.eml` previews locally, and never logs SMTP passwords or API keys.

## Automation Layer

Automation scripts under `scripts/` provide the personal loop:

- `run_weekly.py` processes intelligence, writes a weekly report, and optionally emails it.
- `run_ecosystem.py` focuses on ecosystem sources and writes an ecosystem report.
- `run_alerts.py` writes alerts and skips email when there are no high-signal alerts.
- `run_eval.py` writes lightweight eval reports.

GitHub Actions workflows schedule these scripts and commit changed `data/reports` and `data/state` files only when changes exist. Workflows use minimal `contents: write` permissions and stable bot identity.

## Evaluation Layer

`src/airi/eval/` provides lightweight deterministic quality checks: precision@k, duplicate rate, evidence coverage, and negative-filter presence. Eval reads local latest items and sample/gold labels only. It does not call LLMs, external APIs, databases, or vector stores.

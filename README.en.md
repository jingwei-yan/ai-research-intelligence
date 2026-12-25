# AI Research Intelligence

[简体中文](README.md) · **English**

[![CI](https://github.com/jingwei-yan/ai-research-intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/jingwei-yan/ai-research-intelligence/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

## Overview

AIRI turns papers, open-source projects, research blogs and community discussions into a weekly Markdown digest. It highlights three items, groups the rest by category and keeps scoring details and evidence at the end. You can adjust topics and ranking weights in YAML. The pipeline runs without a model API key, database or persistent server.

Use this repository for recurring reports and a running history of your research interests. The separately maintained AIRI Skill reuses the collection and ranking code for on-demand agent searches. It keeps no search history by default.

**Two editions of the same 40 items**

- [Generated report](docs/examples/weekly-auto.md) shows the actual output. Headings are in Chinese. Titles and excerpts retain their source language.
- [Edited Chinese edition](docs/examples/weekly-edited.md) adds rewritten headlines, commentary and thematic grouping in a separate editorial pass.

[Report archive](data/reports/weekly/) · [Architecture](docs/ARCHITECTURE.md) · [Deployment](docs/DEPLOYMENT.md)

### How a recommendation gets its score

Consider [Staying in the loop](https://openai.com/index/human-oversight-of-ai-research) from the [December 21 report](data/reports/weekly/2026-12-21.md), processed with the current rules.

| Stage | Result |
| --- | --- |
| Topic extraction | AI agents and research automation. The word “identify” no longer matches “IDE”. |
| Source quality | The default weight gives 0.95 × 0.20 = 0.190 points. |
| Novelty | A new item earns 0.080 points. A previously seen URL earns zero for this dimension. |
| Audit | Inspect `scores.breakdowns` and `scores.weights` in the saved snapshot. |

[Scoring rules](docs/SCORING.md) · [Regression tests](tests/test_quality_regressions.py)

## Quick start

Run these commands from the repository root with Python 3.10 or later. The activation command assumes a POSIX shell.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
airi config validate
python scripts/run_weekly.py --no-email
```

Open the file for the current UTC date in [data/reports/weekly/](data/reports/weekly/). The command fetches live data and updates the snapshot and history.

For an **offline preview**, run `python scripts/run_weekly.py --dry-run --no-email` after installation. It reads the local snapshot and writes to `data/reports/preview/weekly/`, leaving published reports and research history untouched.

## Configuration

| Setting | File |
| --- | --- |
| Sources, queries and time windows | [sources.yml](configs/sources.yml) |
| Keywords and negative topic markers | [topics.yml](configs/topics.yml) |
| Weights, alert thresholds and limits | [scoring.yml](configs/scoring.yml) |
| Interests and watchlists | Copy [profile.example.yml](configs/profile.example.yml) and [watchlists.example.yml](configs/watchlists.example.yml) with `local` in place of `example`. |

The default sources are arXiv, GitHub, Hacker News and company blogs. OpenReview and Devpost are optional. A topic appearing across sources indicates overlap. Verify suggested paper–repository links before relying on them.

Scheduled jobs use the smaller of each source’s `max_results` and the global `max_items_per_source`. Each local file replaces its corresponding example in full. Run `airi config validate` after editing.

## Running and troubleshooting

| Task | Command |
| --- | --- |
| Fetch up to ten items per enabled source | `airi fetch all --limit-per-source 10` |
| Rebuild the weekly report and update seen items | `python scripts/run_weekly.py --skip-fetch --no-email` |
| Collect developer ecosystem updates | `python scripts/run_ecosystem.py --no-email` |
| Check the latest snapshot for alerts | `python scripts/run_alerts.py --no-email` |

Check `data/state/source_health.json` for raw counts, normalized counts and errors. Each saved fetch replaces the current snapshot, including single-source commands.

## Automation and privacy

[GitHub Actions](.github/workflows/) schedules reports. Follow the [deployment guide](docs/DEPLOYMENT.md) to configure SMTP secrets and recipients. Workflows can commit reports and state to the repository. Review the [privacy notes](docs/PRIVACY.md) before publishing personal interests or subscriptions.

## Development

```bash
python -m pip install -e '.[dev]'
make check
```

[Connectors](docs/CONNECTORS.md) · [Scoring](docs/SCORING.md) · [MIT license](LICENSE)

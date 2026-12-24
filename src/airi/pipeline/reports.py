"""Render reports from the same in-memory batch that was scored."""

from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from airi.config import AppConfig
from airi.eval import RankingEvaluator
from airi.intelligence import CrossSourceAnalyzer, PaperRepoLinker, TrendEngine
from airi.models import IntelligenceItem
from airi.report import (
    AlertsReportGenerator,
    EcosystemReportGenerator,
    WeeklyReportGenerator,
)
from airi.storage import StateStore
from airi.storage.atomic import atomic_write_text

ReportKind = Literal["weekly", "ecosystem", "alerts"]


def render_report(
    kind: ReportKind,
    items: list[IntelligenceItem],
    config: AppConfig,
    state: StateStore,
) -> str:
    correlations = CrossSourceAnalyzer(config.scoring).analyze(items)
    if kind == "alerts":
        return AlertsReportGenerator(
            alert_threshold=config.scoring.thresholds.strong_signal
        ).generate(items, correlations)

    links = PaperRepoLinker().link(items)
    top = config.scoring.limits.max_report_items
    if kind == "ecosystem":
        return EcosystemReportGenerator(top=top).generate(items, correlations, links)
    trends = TrendEngine(state).analyze(items)
    return WeeklyReportGenerator(top=top).generate(items, trends, correlations, links)


def write_report(directory: Path, markdown: str, *, prefix: str = "") -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{prefix}{datetime.now(timezone.utc).date()}.md"
    atomic_write_text(path, markdown)
    return path


def load_items(state: StateStore) -> list[IntelligenceItem]:
    return [IntelligenceItem.model_validate(row) for row in state.load_latest_items()]


def render_eval_report(state: StateStore) -> Path:
    metrics, markdown = RankingEvaluator().evaluate_and_render(load_items(state))
    for key in sorted(metrics):
        print(f"{key}: {metrics[key]:.3f}")
    return write_report(state.paths.reports_dir / "eval", markdown, prefix="eval-")

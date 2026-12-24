"""Coordinate scheduled reports and decide when to publish the new state."""

from pathlib import Path

from airi.config import AppConfig
from airi.intelligence import NoveltyTracker, TrendEngine
from airi.models import SourceType
from airi.pipeline.analysis import analyze_batch
from airi.pipeline.reports import ReportKind, load_items, render_report, write_report
from airi.pipeline.sources import fetch_batch
from airi.storage import StateStore

ECOSYSTEM_SOURCES = {
    SourceType.GITHUB.value,
    SourceType.HACKERNEWS.value,
    SourceType.COMPANY_BLOGS.value,
    SourceType.DEVPOST.value,
}


def run_report(
    kind: ReportKind,
    config: AppConfig,
    state: StateStore,
    *,
    skip_fetch: bool = False,
    dry_run: bool = False,
) -> Path:
    if dry_run or skip_fetch or kind == "alerts":
        items = load_items(state)
    else:
        sources = config.sources.sources
        if kind == "ecosystem":
            sources = [s for s in sources if s.id in ECOSYSTEM_SOURCES]
        items = fetch_batch(
            sources, state, limit=config.scoring.limits.max_items_per_source
        )

    ranked = analyze_batch(items, config, state)
    markdown = render_report(kind, ranked, config, state)
    directory = state.paths.reports_dir
    if dry_run:
        directory = directory / "preview"
    path = write_report(directory / kind, markdown)

    # Preview and alerts consume the snapshot without changing research history.
    if not dry_run and kind != "alerts":
        state.save_latest_items(item.model_dump(mode="json") for item in ranked)
        if kind == "weekly":
            TrendEngine(state).update_timeseries(ranked)
            NoveltyTracker(state).update_seen(ranked)
    return path

from __future__ import annotations

from typing import Callable

from airi.config import ConfigLoadError
from airi.config.schema import SourceConfig
from airi.connectors import (
    ArxivConnector,
    BaseConnector,
    CompanyBlogsConnector,
    DevpostConnector,
    GitHubConnector,
    HackerNewsConnector,
    OpenReviewConnector,
)
from airi.models import IntelligenceItem
from airi.pipeline.fetch import FetchPipeline
from airi.storage import StateStore

ConnectorFactory = Callable[[SourceConfig], BaseConnector]


def _connector_factories() -> dict[str, ConnectorFactory]:
    return {
        "arxiv": ArxivConnector,
        "github": GitHubConnector,
        "hackernews": HackerNewsConnector,
        "company_blogs": CompanyBlogsConnector,
        "openreview": OpenReviewConnector,
        "devpost": DevpostConnector,
    }


def connector_for(source: SourceConfig, *, days: int | None = None) -> BaseConnector:
    """Build a requested source, even if it is excluded from automatic batches."""
    factory = _connector_factories().get(source.id)
    if factory is None:
        raise ConfigLoadError(f"Unknown enabled source: {source.id}")
    if days is not None:
        # Devpost lists upcoming deadlines. Other feeds look back in time.
        field = "days_ahead" if source.id == "devpost" else "freshness_days"
        source = source.model_copy(update={field: days})
    return factory(source)


def enabled_connectors(
    source_configs: list[SourceConfig],
    *,
    days: int | None = None,
) -> list[BaseConnector]:
    return [connector_for(s, days=days) for s in source_configs if s.enabled]


def fetch_batch(
    sources: list[SourceConfig], state: StateStore, *, limit: int
) -> list[IntelligenceItem]:
    """Collect one batch. Only the caller can replace the previous snapshot."""
    bounded = [
        s.model_copy(update={"max_results": min(limit, s.max_results)}) for s in sources
    ]
    connectors = enabled_connectors(bounded)
    if not connectors:
        raise RuntimeError("No enabled sources selected")
    pipeline = FetchPipeline(connectors, state)
    result = pipeline.run(save=False)
    pipeline.save_diagnostics(result)
    for entry in result.connector_results:
        print(
            f"{entry.source.value}: items={entry.normalized_count}, "
            f"errors={len(entry.errors)}"
        )
    if not result.items and result.total_errors:
        raise RuntimeError("No items collected after source errors")
    if not result.items:
        raise RuntimeError("Empty batch; previous snapshot retained")
    return result.items

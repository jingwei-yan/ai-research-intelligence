"""Extract features, deduplicate, score and sort a batch in memory."""

from airi.config import AppConfig
from airi.intelligence import (
    CrossSourceAnalyzer,
    DedupeEngine,
    EntityExtractor,
    NoveltyTracker,
    TopicExtractor,
    TrendEngine,
)
from airi.models import IntelligenceItem
from airi.rank import ItemRanker, ItemScorer
from airi.storage import StateStore


def analyze_batch(
    items: list[IntelligenceItem], config: AppConfig, state: StateStore
) -> list[IntelligenceItem]:
    items = TopicExtractor(config.topics).apply(items)
    items = EntityExtractor(config.watchlists).apply(items)
    items = DedupeEngine().dedupe(items).items

    history = NoveltyTracker(state).compute(items)
    trends = TrendEngine(state).analyze(items).trends
    # Source diversity is already rewarded separately by CrossSourceAnalyzer.
    growth = {t.topic: t.growth_rate for t in trends if t.previous_window_count > 0}
    scorer = ItemScorer(config.scoring, config.profile)
    scored = []
    for item in items:
        momentum = max((growth[t] for t in item.topics if t in growth), default=0.0)
        scores = scorer.score(
            item, novelty_score=history[item.id].novelty_score, momentum_score=momentum
        )
        scored.append(item.model_copy(update={"scores": scores}))

    correlated = CrossSourceAnalyzer(config.scoring).apply_to_scores(scored)
    return ItemRanker(scorer).rank(correlated)

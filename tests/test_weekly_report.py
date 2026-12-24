from __future__ import annotations

from datetime import datetime, timezone

from airi.intelligence import CrossSourceAnalyzer, PaperRepoLinker, TrendEngine
from airi.models import ItemType, SourceType
from airi.rank import ItemScorer
from airi.report import WeeklyReportGenerator
from airi.storage import StateStore, StoragePaths
from tests.factories import make_item
from tests.test_scorer import SCORING_CONFIG


def _scored(item_id: str, **kwargs: object):  # type: ignore[no-untyped-def]
    item = make_item(item_id=item_id, fetched_at=datetime.now(timezone.utc), **kwargs)
    return item.model_copy(update={"scores": ItemScorer(SCORING_CONFIG).score(item)})


def test_weekly_report_contains_required_sections(tmp_path) -> None:  # type: ignore[no-untyped-def]
    state = StateStore(StoragePaths.default(tmp_path))
    items = [
        _scored("p1", topics=["agents"], item_type=ItemType.PAPER),
        _scored(
            "r1",
            topics=["agents"],
            source=SourceType.GITHUB,
            item_type=ItemType.REPO,
        ),
    ]
    trends = TrendEngine(state).analyze(items)
    correlations = CrossSourceAnalyzer().analyze(items)
    links = PaperRepoLinker().link(items)

    report = WeeklyReportGenerator(
        generated_at=datetime(2026, 5, 27, tzinfo=timezone.utc)
    ).generate(items, trends, correlations, links)

    assert "# AI 技术情报周报 · 2026-05-27" in report
    assert "## 本周先读" in report
    assert "## 主题分布" in report
    assert "## 数据与依据" in report
    assert "## 活动与机会" not in report
    assert "### 01" in report and "### 02" in report
    assert "分数=" not in report.split("<details>")[0]


def test_weekly_report_is_deterministic(tmp_path) -> None:  # type: ignore[no-untyped-def]
    state = StateStore(StoragePaths.default(tmp_path))
    items = [_scored("p1", topics=["agents"]), _scored("p2", topics=["agents"])]
    trends = TrendEngine(state).analyze(items)
    correlations = CrossSourceAnalyzer().analyze(items)

    generator = WeeklyReportGenerator(
        generated_at=datetime(2026, 5, 27, tzinfo=timezone.utc)
    )

    assert generator.generate(items, trends, correlations, []) == generator.generate(
        items,
        trends,
        correlations,
        [],
    )


def test_weekly_report_includes_top_ranked_items_and_evidence(tmp_path) -> None:  # type: ignore[no-untyped-def]
    state = StateStore(StoragePaths.default(tmp_path))
    items = [_scored("p1", topics=["agents"]), _scored("p2", topics=["agents"])]
    trends = TrendEngine(state).analyze(items)

    report = WeeklyReportGenerator(
        generated_at=datetime(2026, 5, 27, tzinfo=timezone.utc)
    ).generate(items, trends, [], [])

    from airi.eval.metrics import evidence_coverage_for_report

    assert "趋势证据" in report
    assert "[来源 1]" in report
    assert evidence_coverage_for_report(report) == 1.0


def test_weekly_report_uses_chinese_score_reasons(tmp_path) -> None:  # type: ignore[no-untyped-def]
    state = StateStore(StoragePaths.default(tmp_path))
    items = [_scored("p1", topics=["agents"])]
    trends = TrendEngine(state).analyze(items)

    report = WeeklyReportGenerator(
        generated_at=datetime(2026, 5, 27, tzinfo=timezone.utc)
    ).generate(items, trends, [], [])

    assert "距今约 0.0 天。（贡献 0.100 分）" in report
    assert "该条目暂无历史记录，按新条目处理。" not in report
    for english_reason in [
        "Existing novelty score",
        "No strong popularity signal",
        "Weighted sum from configured scoring weights",
        "Profile interest matches",
    ]:
        assert english_reason not in report


def test_main_list_has_no_duplicates_or_empty_sections() -> None:
    items = [
        make_item(item_id=str(i), title=f"Paper {i}", url=f"https://example.com/{i}")
        for i in range(6)
    ]
    report = WeeklyReportGenerator().generate(items, None, [], [])
    assert "## 先读这三条" in report
    assert report.count("### 0") == 3
    assert "## 论文 · 3" in report
    assert "## 社区讨论" not in report
    for item in items:
        assert report.count(item.url) == 1

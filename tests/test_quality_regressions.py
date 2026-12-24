from datetime import datetime, timedelta, timezone

import pytest

from airi.config import ConfigLoadError, load_app_config
from airi.config.loader import load_email_config
from airi.config.schema import SourcesConfig, TopicsConfig
from airi.connectors import FakeConnector
from airi.eval.metrics import evidence_coverage_for_report
from airi.intelligence import EntityExtractor, TopicExtractor, TrendEngine
from airi.pipeline.analysis import analyze_batch
from airi.pipeline.sources import enabled_connectors
from airi.storage import StateStore, StoragePaths
from tests.factories import make_item


def test_tokens_and_markup():
    extractor = TopicExtractor(load_app_config().topics)
    item = make_item(title="Identify clients inside storage", abstract="<p>OpenAI</p>")
    assert "devtools" not in extractor.extract(item).topics
    assert EntityExtractor().extract(item).entities == ["OpenAI"]
    item = make_item(title="IDE/CLI for coding-agents")
    assert {"devtools", "coding_agents"} <= set(extractor.extract(item).topics)
    once = extractor.apply([item])
    assert len(extractor.apply(once)[0].extraction_metadata) == 1


def test_identical_snapshots_are_not_summed(tmp_path):
    state = StateStore(StoragePaths.default(tmp_path))
    now = datetime.now(timezone.utc)
    state.save_topic_timeseries(
        {
            (now - timedelta(days=d)).date().isoformat(): {
                "ai_agents": {"item_count": 2}
            }
            for d in (30, 35, 40)
        }
    )
    items = [
        make_item(
            item_id=str(i),
            title=f"Agent {i}",
            abstract=None,
            url=f"https://example.com/{i}",
            fetched_at=now,
            topics=["ai_agents"],
        )
        for i in range(4)
    ]
    trend = TrendEngine(state).analyze(items[:2]).trends[0]
    assert trend.previous_window_count == 2
    assert trend.growth_rate == 0
    assert analyze_batch(items, load_app_config(), state)[0].scores.momentum == 1
    assert analyze_batch(items[:2], load_app_config(), state)[0].scores.momentum == 0


def test_evidence_is_local_to_each_claim():
    assert evidence_coverage_for_report("") is None
    report = "- A (置信度=0.8)\n  证据：\n  - `x`\n  - `y`\n- B (置信度=0.5)\n"
    assert evidence_coverage_for_report(report) == 0.5


@pytest.mark.parametrize("content", ["password: [hidden-token", "oops: hidden-token"])
def test_config_errors_hide_values(tmp_path, content):
    (tmp_path / "email.local.yml").write_text(content)
    with pytest.raises(ConfigLoadError) as caught:
        load_email_config(tmp_path)
    assert "hidden-token" not in str(caught.value)
    assert "email.local.yml" in str(caught.value)


def test_duplicate_ids_and_unknown_connector():
    config = load_app_config()
    src = config.sources.sources[0]
    topic = config.topics.primary_topics[0]
    with pytest.raises(ValueError, match="Duplicate"):
        SourcesConfig(sources=[src, src])
    with pytest.raises(ValueError, match="Duplicate"):
        TopicsConfig(primary_topics=[topic, topic])
    with pytest.raises(ConfigLoadError):
        enabled_connectors([src.model_copy(update={"id": "arxiiv"})])


def test_health_records_hide_remote_error(monkeypatch):
    def fail(**kwargs):
        raise TimeoutError("hidden-token")

    connector = FakeConnector()
    monkeypatch.setattr(connector, "fetch_raw", fail)
    _, result = connector.fetch_and_normalize()
    assert "TimeoutError" in result.errors[0]
    assert "hidden-token" not in result.errors[0]


def test_preview_leaves_official_report_untouched(tmp_path):
    from airi.pipeline.jobs import run_report

    state = StateStore(StoragePaths.default(tmp_path))
    state.save_latest_items([make_item().model_dump(mode="json")])
    cfg = load_app_config()
    official = run_report("weekly", cfg, state, skip_fetch=True)
    before = official.read_bytes()
    preview = run_report("weekly", cfg, state, dry_run=True)
    assert preview != official and preview.exists()
    assert official.read_bytes() == before


def test_fetch_limits_and_empty_batch(tmp_path, monkeypatch):
    from airi.pipeline.sources import fetch_batch

    state = StateStore(StoragePaths.default(tmp_path))
    src = load_app_config().sources.sources[0]
    observed = []

    def factory(config):
        observed.append(config.max_results)
        return FakeConnector(item_count=0)

    monkeypatch.setattr(
        "airi.pipeline.sources._connector_factories", lambda: {src.id: factory}
    )
    for limit in (2, 100):
        with pytest.raises(RuntimeError, match="Empty batch"):
            fetch_batch([src], state, limit=limit)
    assert observed == [2, src.max_results]

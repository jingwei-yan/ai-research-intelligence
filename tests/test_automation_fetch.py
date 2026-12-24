from pathlib import Path
from unittest.mock import patch

import pytest

from airi.config import load_app_config
from airi.connectors import FakeConnector
from airi.models import SourceType
from airi.pipeline.jobs import run_report
from airi.pipeline.reports import load_items
from airi.storage import StateStore, StoragePaths
from tests.factories import make_item


@pytest.fixture
def state(tmp_path: Path) -> StateStore:
    store = StateStore(StoragePaths.default(tmp_path))
    store.save_latest_items([make_item().model_dump(mode="json")])
    return store


def selected_config(factories):
    config = load_app_config()
    config.sources.sources = [s for s in config.sources.sources if s.id in factories]
    return config


def fake(source: SourceType, fail: bool = False) -> FakeConnector:
    connector = FakeConnector(item_count=2, fail_fetch=fail)
    connector.source = source
    return connector


@pytest.mark.parametrize("kind,count", [("weekly", 2), ("ecosystem", 1)])
def test_batch_scope(state, kind, count):
    factories = {
        "arxiv": lambda _: fake(SourceType.ARXIV),
        "github": lambda _: fake(SourceType.GITHUB),
    }
    with patch("airi.pipeline.sources._connector_factories", return_value=factories):
        run_report(kind, selected_config(factories), state)
    assert state.load_last_run()["source_count"] == count
    assert state.load_last_run()["total_items"] == 2 * count
    assert "github" in state.load_source_health()


def test_partial_failure(state):
    factories = {
        "arxiv": lambda _: fake(SourceType.ARXIV, True),
        "github": lambda _: fake(SourceType.GITHUB),
    }
    with patch("airi.pipeline.sources._connector_factories", return_value=factories):
        run_report("weekly", selected_config(factories), state)
    assert state.load_last_run()["total_errors"] == 1
    assert {item.source for item in load_items(state)} == {SourceType.GITHUB}


def test_failed_fetch_keeps_snapshot(state):
    before = state.load_latest_items()
    factories = {"github": lambda _: fake(SourceType.GITHUB, True)}
    with patch("airi.pipeline.sources._connector_factories", return_value=factories):
        with pytest.raises(RuntimeError, match="No items"):
            run_report("weekly", selected_config(factories), state)
    assert state.load_last_run()["total_errors"] == 1
    assert state.load_latest_items() == before
    assert not state.load_seen_items()


def test_repeated_run_uses_history(state):
    for expected in (1.0, 0.0):
        run_report("weekly", load_app_config(), state, skip_fetch=True)
        assert load_items(state)[0].scores.novelty == expected


@pytest.mark.parametrize("kind", ["weekly", "alerts", "ecosystem"])
def test_preview_preserves_state(state, kind):
    before = state.load_latest_items()
    assert run_report(kind, load_app_config(), state, dry_run=True).exists()
    assert state.load_latest_items() == before
    assert not state.load_topic_timeseries()
    assert not state.load_seen_items()


def test_report_failure_preserves_state(state):
    before = state.load_latest_items()
    with patch("airi.pipeline.jobs.write_report", side_effect=OSError("disk")):
        with pytest.raises(OSError, match="disk"):
            run_report("weekly", load_app_config(), state, skip_fetch=True)
    assert state.load_latest_items() == before
    assert not state.load_seen_items()

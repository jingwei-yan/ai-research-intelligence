from __future__ import annotations

import pytest
from typer.testing import CliRunner

from airi.cli import app
from airi.config.schema import SourceConfig
from airi.connectors import FakeConnector
from airi.pipeline import sources

runner = CliRunner()


def test_cli_airi_fetch_fake_works(isolated_cwd) -> None:  # type: ignore[no-untyped-def]
    result = runner.invoke(app, ["fetch", "fake", "--limit", "2", "--no-save"])

    assert result.exit_code == 0
    assert "Total items: 2" in result.output
    assert "Total errors: 0" in result.output
    assert "Source unknown: raw=2, normalized=2, errors=0" in result.output


@pytest.mark.parametrize(
    ("command", "source_id", "factory"),
    [
        ("arxiv", "arxiv", "ArxivConnector"),
        ("github", "github", "GitHubConnector"),
        ("hn", "hackernews", "HackerNewsConnector"),
        ("company", "company_blogs", "CompanyBlogsConnector"),
        ("openreview", "openreview", "OpenReviewConnector"),
        ("devpost", "devpost", "DevpostConnector"),
    ],
)
@pytest.mark.parametrize("days", [None, 3])
def test_explicit_source_fetch(
    command: str,
    source_id: str,
    factory: str,
    days: int | None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    received: list[SourceConfig] = []

    def capture(config: SourceConfig) -> FakeConnector:
        received.append(config)
        return FakeConnector(item_count=4)

    monkeypatch.setattr(sources, factory, capture)
    args = ["fetch", command, "--limit", "2", "--no-save"]
    if days is not None:
        args.extend(["--days", str(days)])
    result = runner.invoke(app, args)

    assert result.exit_code == 0, result.output
    assert "Total items: 2" in result.output
    assert "Total errors: 0" in result.output
    assert "Source unknown: raw=2, normalized=2, errors=0" in result.output
    (config,) = received
    assert config.id == source_id
    if days is not None:
        window = config.days_ahead if source_id == "devpost" else config.freshness_days
        assert window == days

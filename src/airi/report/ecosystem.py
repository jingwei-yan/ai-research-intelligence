from __future__ import annotations

from datetime import datetime, timezone

from airi.intelligence import CrossSourceSignal, PaperRepoLink
from airi.models import IntelligenceItem, ItemType
from airi.report.markdown import (
    MarkdownReportRenderer,
    format_item_line,
    safe_markdown_text,
)
from airi.report.weekly import _ranked, _top_reason


class EcosystemReportGenerator:
    def __init__(
        self,
        *,
        top: int = 10,
        generated_at: datetime | None = None,
    ) -> None:
        self.top = top
        self.generated_at = generated_at
        self.renderer = MarkdownReportRenderer()

    def generate(
        self,
        items: list[IntelligenceItem],
        correlations: list[CrossSourceSignal],
        paper_repo_links: list[PaperRepoLink],
    ) -> str:
        date = (self.generated_at or datetime.now(timezone.utc)).date().isoformat()
        ranked = _ranked(items)
        return self.renderer.render_ecosystem(
            f"AI 生态雷达 - {date}",
            [
                (
                    "GitHub / DevTools 项目",
                    _items_section(_type(ranked, ItemType.REPO, self.top)),
                ),
                (
                    "社区信号",
                    _items_section(_type(ranked, ItemType.DISCUSSION, self.top)),
                ),
                (
                    "公司 / 实验室动态",
                    _items_section(_type(ranked, ItemType.COMPANY_UPDATE, self.top)),
                ),
                (
                    "黑客松 / 机会",
                    _items_section(_type(ranked, ItemType.HACKATHON, self.top)),
                ),
                ("跨源信号", _correlation_section(correlations)),
                ("Paper-Repo 关联", _link_section(paper_repo_links)),
            ],
        )


def _type(
    items: list[IntelligenceItem],
    item_type: ItemType,
    limit: int,
) -> list[IntelligenceItem]:
    return [item for item in items if item.item_type == item_type][:limit]


def _items_section(items: list[IntelligenceItem], *, ranked: bool = False) -> str:
    if not items:
        return "暂无条目。"
    lines = []
    for index, item in enumerate(items, start=1):
        line = format_item_line(item, index if ranked else None)
        reason = _top_reason(item)
        if reason:
            line += f" — 原因：{safe_markdown_text(reason)}"
        lines.append(line)
    return "\n".join(lines)


def _correlation_section(signals: list[CrossSourceSignal]) -> str:
    if not signals:
        return "暂无跨源信号。"
    lines = []
    for signal in sorted(signals, key=lambda item: (-item.strength, item.topic)):
        lines.append(
            f"- {safe_markdown_text(signal.topic)}: 强度={signal.strength:.2f}; "
            f"来源={', '.join(signal.sources)}; 条目数={len(signal.item_ids)}"
        )
    return "\n".join(lines)


def _link_section(links: list[PaperRepoLink]) -> str:
    if not links:
        return "暂无 Paper-Repo 关联。"
    lines = []
    for link in links:
        terms = ", ".join(link.matched_terms) if link.matched_terms else "暂无"
        lines.append(
            f"- `{link.paper_item_id}` -> `{link.repo_item_id}` "
            f"置信度={link.confidence:.2f}; "
            f"原因={safe_markdown_text(link.reason)}; "
            f"匹配={safe_markdown_text(terms)}"
        )
    return "\n".join(lines)

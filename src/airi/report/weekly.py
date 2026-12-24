from __future__ import annotations

import re
from collections import Counter
from datetime import datetime, timezone
from html import escape, unescape
from typing import Any

from airi.intelligence import CrossSourceSignal, PaperRepoLink
from airi.models import IntelligenceItem, ItemType, TrendClaim
from airi.report.markdown import (
    MarkdownReportRenderer,
    safe_markdown_text,
)


class WeeklyReportGenerator:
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
        trends: Any,
        correlations: list[CrossSourceSignal],
        paper_repo_links: list[PaperRepoLink],
    ) -> str:
        ranked = _ranked(items)
        claims = _trend_claims(trends)
        date = (self.generated_at or datetime.now(timezone.utc)).date().isoformat()
        picks = ranked[: min(3, self.top)]
        sections: list[tuple[str, str]] = []
        if picks:
            heading = "先读这三条" if len(picks) == 3 else "本周先读"
            sections.append((heading, _highlights(picks)))
        for kind, label in CATEGORIES.items():
            group = [i for i in ranked[len(picks) :] if i.item_type == kind][: self.top]
            if group:
                sections.append((f"{label} · {len(group)}", _list(group)))
        other = [i for i in ranked[len(picks) :] if i.item_type not in CATEGORIES]
        if other:
            sections.append(("其他", _list(other[: self.top])))
        if correlations:
            sections.append(("主题分布", _topics(correlations)))
        details = _details(ranked[: self.top], claims, paper_repo_links, ranked)
        if details:
            sections.append(("数据与依据", details))
        title = f"AI 技术情报周报 · {date}"
        report = self.renderer.render_weekly(title, sections)
        counts = Counter(_source(i) for i in ranked)
        sources = " · ".join(f"{k} {v}" for k, v in counts.most_common())
        summary = f"**共 {len(items)} 条**" + (f"　{sources}" if sources else "")
        return report.replace("\n", f"\n\n{summary}\n", 1)


CATEGORIES = {
    ItemType.PAPER: "论文",
    ItemType.REPO: "开源项目",
    ItemType.COMPANY_UPDATE: "机构动态",
    ItemType.DISCUSSION: "社区讨论",
    ItemType.HACKATHON: "活动与机会",
}
TOPICS = {
    "ai_agents": "AI 智能体",
    "coding_agents": "编程智能体",
    "llm_infra": "大模型基础设施",
    "agent_memory": "智能体记忆",
    "devtools": "开发工具",
    "research_automation": "研究自动化",
    "protocols": "协议与互操作",
}
SOURCES = {
    "arxiv": "arXiv",
    "github": "GitHub",
    "hackernews": "Hacker News",
    "company_blogs": "机构博客",
    "openreview": "OpenReview",
    "devpost": "Devpost",
}


def _source(item: IntelligenceItem) -> str:
    return SOURCES.get(item.source.value, item.source.value)


def _link(title: str, url: str) -> str:
    text = safe_markdown_text(escape(title, quote=False))
    return f"[{text}](<{url}>)"


def _highlights(items: list[IntelligenceItem]) -> str:
    blocks = []
    for index, item in enumerate(items, 1):
        label = CATEGORIES.get(item.item_type, _source(item))
        heading = f"### {index:02d}　{label} · {_link(item.title, item.url)}"
        raw = item.abstract or item.content_snippet or ""
        text = " ".join(re.sub(r"<[^>]*>", " ", unescape(raw)).split())
        if len(text) > 240:
            end = max(text.rfind(c, 0, 240) for c in (". ", "。", "? "))
            text = text[: end + 1] if end > 55 else text[:235].rsplit(" ", 1)[0] + "…"
        blocks.append(
            heading
            + ("\n\n" + safe_markdown_text(escape(text, quote=False)) if text else "")
        )
    return "\n\n".join(blocks)


def _list(items: list[IntelligenceItem]) -> str:
    if items and items[0].item_type == ItemType.REPO:
        rows = ["| 开源项目 | 项目简介 |", "| --- | --- |"]
        for item in items:
            raw = item.content_snippet or item.abstract or ""
            desc = " ".join(unescape(raw).split())
            if len(desc) > 120:
                desc = desc[:117].rsplit(" ", 1)[0] + "…"
            description = safe_markdown_text(escape(desc, quote=False)) or "—"
            rows.append(f"| {_link(item.title, item.url)} | {description} |")
        return "\n".join(rows)
    return "\n".join("- " + _link(item.title, item.url) for item in items)


def _topics(signals: list[CrossSourceSignal]) -> str:
    lines = [
        "同一条内容可以涉及多个主题。",
        "",
        "| 主题 | 条目 | 来源数 |",
        "| --- | ---: | ---: |",
    ]
    for signal in sorted(signals, key=lambda s: (-len(s.item_ids), s.topic)):
        topic = TOPICS.get(signal.topic, safe_markdown_text(signal.topic))
        lines.append(f"| {topic} | {len(signal.item_ids)} | {len(signal.sources)} |")
    return "\n".join(lines)


def _details(
    top: list[IntelligenceItem],
    claims: list[TrendClaim],
    links: list[PaperRepoLink],
    items: list[IntelligenceItem],
) -> str:
    rows = []
    if any(i.scores for i in top):
        rows.append("**排序依据** · 总分用于同批比较，括号内为贡献最大的分项。")
        for i in top:
            if i.scores:
                title = safe_markdown_text(escape(i.title, quote=False))
                reason = safe_markdown_text(_top_reason(i) or "")
                rows.append(
                    f"- **{i.scores.final_score:.3f}** "
                    f"{title[:42]}{'…' if len(title) > 42 else ''}　{reason}"
                )
    if claims:
        rows.append("\n**趋势证据** · 缺少历史基数时，仅展示本期记录。")
        for c in claims:
            topic = TOPICS.get(c.topic, safe_markdown_text(c.topic))
            prev = int(c.metrics.get("previous_window_count", 0))
            now = int(c.metrics.get("current_count", 0))
            count = f"{prev} → {now} 条" if prev else f"本期 {now} 条"
            refs = "、".join(
                _link(f"来源 {n}", r.url) for n, r in enumerate(c.evidence_refs, 1)
            )
            rows.append(f"- {topic} · {count} (置信度={c.confidence:.2f})　{refs}")
    if links:
        rows.append("\n**可能相关的论文和项目** · 仅由规则匹配，未确认官方实现。")
        index = {i.id: i for i in items}
        for pair in links:
            paper, repo = index.get(pair.paper_item_id), index.get(pair.repo_item_id)
            if paper and repo:
                terms = safe_markdown_text(", ".join(pair.matched_terms))
                rows.append(
                    f"- {_link(paper.title, paper.url)} ↔ "
                    f"{_link(repo.title, repo.url)}（{terms or '候选'}）"
                )
    if not rows:
        return ""
    return (
        "<details>\n<summary>展开查看评分、趋势证据与候选关联</summary>\n\n"
        + "\n".join(rows)
        + "\n\n</details>"
    )


def _ranked(items: list[IntelligenceItem]) -> list[IntelligenceItem]:
    return sorted(
        items,
        key=lambda item: (
            -(item.scores.final_score if item.scores is not None else 0.0),
            item.title,
            item.id,
        ),
    )


def _trend_claims(trends: Any) -> list[TrendClaim]:
    if trends is None:
        return []
    claims = getattr(trends, "claims", trends)
    if isinstance(claims, list):
        return claims
    return []


def _top_reason(item: IntelligenceItem) -> str | None:
    if item.scores is None:
        return None
    candidates = [
        breakdown
        for breakdown in item.scores.breakdowns
        if breakdown.dimension != "final_score"
    ]
    if not candidates:
        return None
    weights = item.scores.weights
    if not weights:  # Older snapshots did not save the active profile.
        return max(candidates, key=lambda b: b.score).reason
    best = max(candidates, key=lambda b: b.score * weights.get(b.dimension, 0.0))
    contribution = best.score * weights.get(best.dimension, 0.0)
    if contribution <= 0:
        return None
    return f"{best.reason}（贡献 {contribution:.3f} 分）"

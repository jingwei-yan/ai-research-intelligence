"""Literal keyword matching with boundaries around English tokens."""

import re
from functools import lru_cache
from html import unescape

from airi.normalize import normalize_for_matching


@lru_cache(maxsize=1024)
def _pattern(term: str) -> re.Pattern[str]:
    left = r"(?<![a-z0-9])" if term[0].isascii() and term[0].isalnum() else ""
    right = r"(?![a-z0-9])" if term[-1].isascii() and term[-1].isalnum() else ""
    phrase = r"[\s_‐‑-]+".join(re.escape(word) for word in term.split())
    return re.compile(left + phrase + right)


def contains_term(text: str, term: str) -> bool:
    return bool(term and _pattern(term).search(text))


def normalize_field(text: str) -> str:
    # Feed markup and slash-separated tags must not concatenate adjacent words.
    text = re.sub(r"<[^>]+>", " ", unescape(text))
    return normalize_for_matching(re.sub(r"[/,;:()|]", " ", text))

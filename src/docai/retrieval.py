"""Rank passages within a single contract using BM25 and retain source offsets."""

import math
import re
from collections import Counter
from dataclasses import dataclass

from pydantic import BaseModel

WORD = re.compile(r"[^\W_]+", re.UNICODE)
PARAGRAPH = re.compile(r"\S[\s\S]*?(?=\n[ \t\r]*\n|\Z)")
WINDOW_WORDS = 100
STRIDE_WORDS = 80


@dataclass(frozen=True)
class SourcePage:
    text: str
    number: int | None


class Passage(BaseModel):
    text: str
    page_number: int | None
    start: int
    end: int


class SearchResult(BaseModel):
    matches: list[Passage]
    pdf_pages: int | None
    pages_without_text: list[int]


def _passages(page: SourcePage):
    for paragraph in PARAGRAPH.finditer(page.text):
        words = list(WORD.finditer(paragraph.group()))
        for first in range(0, len(words), STRIDE_WORDS):
            selected = words[first:first + WINDOW_WORDS]
            last_window = first + len(selected) == len(words)
            start = paragraph.start() + (words[first].start() if first else 0)
            end = paragraph.end() if last_window else paragraph.start() + selected[-1].end()
            text = page.text[start:end].rstrip()
            yield Passage(text=text, start=start, end=start + len(text), page_number=page.number), Counter(
                word.group().casefold() for word in selected
            )
            if last_window:
                break


def search_passages(pages: list[SourcePage], query: str, limit: int = 5) -> list[Passage]:
    terms = {word.casefold() for word in WORD.findall(query)}
    if not terms:
        raise ValueError("Hãy nhập từ khóa chứa chữ hoặc số.")
    candidates = [entry for page in pages for entry in _passages(page)]
    if not candidates:
        return []
    lengths = [counts.total() for _, counts in candidates]
    average = sum(lengths) / len(candidates)
    frequency = Counter(term for _, counts in candidates for term in terms.intersection(counts))
    weights = {
        term: math.log1p((len(candidates) - frequency[term] + 0.5) / (frequency[term] + 0.5))
        for term in sorted(frequency)
    }

    ranked = []
    for (passage, counts), length in zip(candidates, lengths):
        norm = 1.2 * (0.25 + 0.75 * length / average)
        score = sum(weight * counts[term] * 2.2 / (counts[term] + norm)
                    for term, weight in weights.items())
        if score > 0:
            ranked.append((score, passage))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [passage for _, passage in ranked[:limit]]

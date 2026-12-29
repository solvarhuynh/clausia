"""Phép đo truy xuất khi đáp án là các khoảng ký tự trong hợp đồng.

Một đoạn "liên quan" khi phần giao với một đáp án chiếm ít nhất nửa bên ngắn hơn. Quy tắc
này nhận cả đáp án ngắn nằm gọn trong đoạn lẫn điều khoản dài trải qua nhiều đoạn.
"""

import math
from typing import NamedTuple

from clausia.types import Passage

MIN_OVERLAP = 0.5


class Span(NamedTuple):
    page_number: int | None
    start: int
    end: int


def _overlap(passage: Passage, span: Span) -> int:
    if passage.page_number != span.page_number:
        return 0
    return max(0, min(passage.end, span.end) - max(passage.start, span.start))


def is_relevant(passage: Passage, spans: list[Span]) -> bool:
    return any(
        _overlap(passage, span)
        >= MIN_OVERLAP * min(passage.end - passage.start, span.end - span.start)
        for span in spans
        if span.end > span.start
    )


def reciprocal_rank(relevance: list[bool]) -> float:
    return next((1 / rank for rank, hit in enumerate(relevance, 1) if hit), 0.0)


def ndcg(relevance: list[bool], total_relevant: int, k: int) -> float:
    """nDCG@k nhị phân. `total_relevant` là số đoạn liên quan trong cả hợp đồng."""
    ideal = sum(1 / math.log2(rank + 1) for rank in range(1, min(total_relevant, k) + 1))
    gain = sum(1 / math.log2(rank + 1) for rank, hit in enumerate(relevance[:k], 1) if hit)
    return gain / ideal if ideal else 0.0


def span_recall(hits: list[Passage], spans: list[Span]) -> float:
    """Tỷ lệ ký tự đáp án nằm trong ít nhất một đoạn trả về."""
    gold = {(s.page_number, i) for s in spans for i in range(s.start, s.end)}
    found = {(p.page_number, i) for p in hits for i in range(p.start, p.end)}
    return len(gold & found) / len(gold) if gold else 0.0

"""Cắt câu mà vẫn giữ offset về trang gốc."""

import re
from collections.abc import Iterator

from clausia.types import Passage, SourcePage

# Dấu chấm phải có khoảng trắng theo sau, để không cắt "9.1" hay "1.000.000".
BOUNDARY = re.compile(r"(?<=[.;:!?])\s+(?=\S)|\n[ \t\r]*\n\s*")
MAX_CHARACTERS = 600


def sentences(page: SourcePage) -> Iterator[Passage]:
    start = 0
    for boundary in [*BOUNDARY.finditer(page.text), None]:
        end = boundary.start() if boundary else len(page.text)
        text = page.text[start:end]
        lead = len(text) - len(text.lstrip())
        if text.strip():
            yield cut(page, start + lead, start + len(text.rstrip()))
        if boundary:
            start = boundary.end()


def around(page: SourcePage, start: int, end: int) -> Passage:
    """Câu chứa `[start, end)`, tối đa khoảng `MAX_CHARACTERS` ký tự."""
    low = max(0, start - MAX_CHARACTERS // 2)
    high = min(len(page.text), end + MAX_CHARACTERS // 2)
    for boundary in BOUNDARY.finditer(page.text, low, high):
        if boundary.end() <= start:
            low = boundary.end()
        elif boundary.start() >= end:
            high = boundary.start()
            break
    while low < start and page.text[low].isspace():
        low += 1
    while high > end and page.text[high - 1].isspace():
        high -= 1
    return cut(page, low, high)


def cut(page: SourcePage, start: int, end: int) -> Passage:
    return Passage(text=page.text[start:end], page_number=page.number, start=start, end=end)

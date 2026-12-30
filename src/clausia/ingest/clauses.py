"""Chia hợp đồng tại tiêu đề điều khoản, để một đoạn không chứa hai điều khác nhau."""

import re
from collections.abc import Iterator

from clausia.ingest.chunking import WORD
from clausia.types import Passage, SourcePage

MAX_WORDS = 150

# Số điều ở đầu dòng, theo sau là chữ đầu tiên của tiêu đề (nếu có).
_NUMBERED = re.compile(
    r"^[ \t]*(?:"
    r"(?:SECTION|ARTICLE|Section|Article)[ \t]+(?:\d+(?:\.\d+)*|[IVXLC]+)\b[.:]?"
    r"|(?:Điều|Chương|Phụ lục)[ \t]+(?:\d+|[IVXLC]+)[ \t]*[.:–-]"
    r"|(?:ĐIỀU|CHƯƠNG|PHỤ LỤC)[ \t]+(?:\d+|[IVXLC]+)\b[ \t]*[.:–-]?"
    r"|\d{1,3}(?:\.\d{1,3})+\.?(?=\s)"
    r"|\d{1,3}[.)](?=\s)"
    r")[ \t]*[\"“(]?(?P<title>[^\s\"“(])?",
    re.MULTILINE,
)


def split_clauses(pages: list[SourcePage], max_words: int = MAX_WORDS) -> list[Passage]:
    """Mỗi tiêu đề mở một đoạn mới; điều khoản dài hơn `max_words` từ được chia tiếp.

    Mỗi đoạn nằm trong một trang, nên điều khoản vắt qua hai trang thành hai đoạn và mỗi đoạn vẫn
    dẫn đúng trang của nó.
    """
    if max_words < 1:
        raise ValueError("max_words phải từ 1 trở lên.")
    return [passage for page in pages for passage in _split_page(page, max_words)]


def _headings(text: str) -> Iterator[int]:
    for match in _NUMBERED.finditer(text):
        title = match["title"]
        # Dòng bị ngắt giữa câu ("Section 4 of this Agreement", "2.5 times") tiếp bằng chữ thường.
        if title is None or title.isupper():
            yield match.start()


def _split_page(page: SourcePage, max_words: int) -> Iterator[Passage]:
    bounds = [0, *_headings(page.text), len(page.text)]
    for section_start, section_end in zip(bounds, bounds[1:], strict=False):
        words = list(WORD.finditer(page.text, section_start, section_end))
        for first in range(0, len(words), max_words):
            following = first + max_words
            start = words[first].start() if first else section_start
            end = words[following].start() if following < len(words) else section_end
            text = page.text[start:end]
            start += len(text) - len(text.lstrip())
            text = text.strip()
            yield Passage(text=text, start=start, end=start + len(text), page_number=page.number)

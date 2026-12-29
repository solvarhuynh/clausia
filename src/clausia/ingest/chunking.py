"""Chia trang thành các đoạn để xếp hạng, giữ offset về văn bản gốc."""

import re
from collections.abc import Iterator

from clausia.types import Passage, SourcePage

WORD = re.compile(r"[^\W_]+", re.UNICODE)
PARAGRAPH = re.compile(r"\S[\s\S]*?(?=\n[ \t\r]*\n|\Z)")
WINDOW_WORDS = 100
STRIDE_WORDS = 80


def split_passages(
    pages: list[SourcePage], window: int = WINDOW_WORDS, stride: int = STRIDE_WORDS
) -> list[Passage]:
    """Tách theo dòng trống; đoạn dài hơn `window` từ được cắt bằng cửa sổ trượt.

    Mỗi đoạn nằm trong một trang, vì vậy điều khoản vắt qua hai trang bị chia đôi.
    """
    if not 1 <= stride <= window:
        raise ValueError("Cần 1 <= stride <= window để không bỏ sót từ.")
    return [passage for page in pages for passage in _split_page(page, window, stride)]


def _split_page(page: SourcePage, window: int, stride: int) -> Iterator[Passage]:
    for paragraph in PARAGRAPH.finditer(page.text):
        words = list(WORD.finditer(paragraph.group()))
        for first in range(0, len(words), stride):
            selected = words[first : first + window]
            is_last = first + len(selected) == len(words)
            start = paragraph.start() + (words[first].start() if first else 0)
            end = paragraph.end() if is_last else paragraph.start() + selected[-1].end()
            text = page.text[start:end].rstrip()
            yield Passage(text=text, start=start, end=start + len(text), page_number=page.number)
            if is_last:
                break

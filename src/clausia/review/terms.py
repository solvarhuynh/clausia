"""Nhặt số tiền, ngày, thời hạn và tỷ lệ phần trăm kèm câu chứa chúng."""

import re

from clausia.review.text import around
from clausia.types import KeyTerm, SourcePage

MAX_TERMS = 200

_MONTHS = (
    r"(?:january|february|march|april|may|june|july|august|september|october|november|december)"
)
_NUMBER = r"\d+(?:[.,]\d+)*"
_DIGITS = r"(?:one|two|three|four|five|six|seven|eight|nine)"
_TENS = r"(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)"
_BELOW_100 = rf"(?:{_TENS}(?:[ -]{_DIGITS})?|ten|eleven|twelve|fifteen|eighteen|{_DIGITS})"
_WORDS = rf"(?:one hundred(?: and)? {_BELOW_100}|{_BELOW_100})"
_CURRENCY = r"(?:US\$|\$|€|£|₫|\b(?:USD|EUR|GBP|VND|VNĐ))"
_ENGLISH_UNITS = r"(?:(?:business|calendar|working) )?(?:days?|weeks?|months?|years?)"

# Thứ tự quan trọng: ngày được nhận trước, để "tháng 5 năm 2026" không bị đọc thành thời hạn.
PATTERNS = {
    "date": (
        rf"\b{_MONTHS} \d{{1,2}},? \d{{4}}\b",
        rf"\b\d{{1,2}}(?:st|nd|rd|th)?(?: day of)? {_MONTHS},? \d{{4}}\b",
        r"\bngày \d{1,2} tháng \d{1,2} năm \d{4}\b",
        r"\b\d{1,2}[/-]\d{1,2}[/-]\d{4}\b",
    ),
    "money": (
        rf"{_CURRENCY} ?{_NUMBER}(?: (?:thousand|million|billion))?",
        rf"\b{_NUMBER} ?(?:(?:nghìn|triệu|tỷ) )?(?:đồng|VND|VNĐ|USD|dollars|euros)\b",
    ),
    "percent": (rf"\b{_NUMBER} ?%", rf"\b(?:{_NUMBER}|{_WORDS}) per ?cent\b"),
    "duration": (
        rf"\b(?:{_WORDS} ?\( ?\d+ ?\)|{_NUMBER}|{_WORDS})[ -]{_ENGLISH_UNITS}\b",
        r"\b\d+ (?:\([^()]{1,30}\) )?(?:ngày|tuần|tháng|năm)(?: làm việc)?\b",
    ),
}
_COMPILED = {
    kind: re.compile("|".join(patterns).replace(" ", r"\s"), re.IGNORECASE)
    for kind, patterns in PATTERNS.items()
}


def key_terms(pages: list[SourcePage]) -> list[KeyTerm]:
    """Theo thứ tự trong hợp đồng. Mỗi giá trị chỉ xuất hiện một lần trong cùng một câu."""
    found: list[KeyTerm] = []
    for page in pages:
        taken: list[tuple[int, int]] = []
        for kind, pattern in _COMPILED.items():
            for match in pattern.finditer(page.text):
                start, end = match.span()
                if any(start < b and a < end for a, b in taken):
                    continue
                taken.append((start, end))
                value = " ".join(match.group().split())
                found.append(KeyTerm(kind=kind, value=value, source=around(page, start, end)))
    unique = {(term.kind, term.value.casefold(), term.source.text): term for term in found}
    order = {page.number: i for i, page in enumerate(pages)}
    terms = sorted(unique.values(), key=lambda t: (order[t.source.page_number], t.source.start))
    return terms[:MAX_TERMS]

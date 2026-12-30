"""Nhặt số tiền, ngày, thời hạn và tỷ lệ phần trăm kèm câu chứa chúng."""

import re

from clausia.review.text import around
from clausia.types import KeyTerm, SourcePage

MAX_TERMS = 200

_MONTHS = (
    r"(?:january|february|march|april|may|june|july|august|september|october|november|december)"
)
# Chỉ bắt đầu ở đầu dãy số. Không có điều kiện này, "1,1,1,…" bị quét lại từ mọi vị trí.
_NUMBER = r"(?<!\d[.,])\d+(?:[.,]\d+)*"
_DIGITS = r"(?:one|two|three|four|five|six|seven|eight|nine)"
_TENS = r"(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)"
_BELOW_100 = rf"(?:{_TENS}(?:[ -]{_DIGITS})?|ten|eleven|twelve|fifteen|eighteen|{_DIGITS})"
_WORDS = rf"(?:one hundred(?: and)? {_BELOW_100}|{_BELOW_100})"
_CODES = r"(?:USD|EUR|GBP|VND|VNĐ|SGD|JPY|CNY|RMB|KRW|THB|HKD|TWD|AUD|CAD|CHF)"
# "S$" và "HK$" phải giữ cả tiền tố, vì "$1,200" một mình bị đọc thành đô la Mỹ.
_CURRENCY = rf"(?:(?:\b(?:US|HK|NT|S|A|C))?\$|€|£|₫|\b{_CODES})"
_ENGLISH_UNITS = r"(?:(?:business|calendar|working) )?(?:days?|weeks?|months?|years?)"

_VIETNAMESE_WORDS = r"(?:một|hai|ba|bốn|tư|năm|lăm|sáu|bảy|bẩy|tám|chín|mười|mươi|mốt|trăm|linh|lẻ)"

# Thứ tự quan trọng: ngày được nhận trước, để "tháng 5 năm 2026" không bị đọc thành thời hạn.
PATTERNS = {
    "date": (
        rf"\b{_MONTHS} \d{{1,2}},? \d{{4}}\b",
        rf"\b\d{{1,2}}(?:st|nd|rd|th)?(?: day of)? {_MONTHS},? \d{{4}}\b",
        r"\bngày \d{1,2} tháng \d{1,2} năm \d{4}\b",
        r"\btháng \d{1,2}(?: năm |[/-])\d{4}\b",
        r"\b\d{1,2}([/.-])\d{1,2}\1\d{4}\b",
        r"\b\d{4}-\d{2}-\d{2}\b",
    ),
    "money": (
        rf"{_CURRENCY} ?{_NUMBER}(?: (?:thousand|million|billion))?",
        rf"\b{_NUMBER} ?(?:(?:nghìn|ngàn|triệu|tỷ|tỉ) )?(?:đồng|{_CODES}|dollars|euros)\b",
        r"\b\d{1,3}(?:[.,]\d{3})+ ?(?:đ\b|₫)",
    ),
    "percent": (
        rf"\b{_NUMBER} ?%",
        rf"\b{_NUMBER} phần trăm\b",
        rf"\b(?:{_NUMBER}|{_WORDS}) per ?cent\b",
    ),
    "duration": (
        rf"\b(?:{_WORDS} ?\( ?\d+ ?\)|{_NUMBER}|{_WORDS})[ -]{_ENGLISH_UNITS}\b",
        rf"(?:\b\d+ (?:\([^()]{{1,30}}\) )?|(?:\b{_VIETNAMESE_WORDS} ){{0,8}}\( ?\d+ ?\) )"
        # "Quý 1 năm 2026" là mốc thời gian, không phải thời hạn một năm.
        r"(?:ngày|tuần|tháng|năm(?! \d{4}\b))(?: làm việc)?\b",
    ),
}
_COMPILED = {
    kind: re.compile("|".join(patterns).replace(" ", r"\s"), re.IGNORECASE)
    for kind, patterns in PATTERNS.items()
}


def key_terms(pages: list[SourcePage]) -> list[KeyTerm]:
    """Theo thứ tự trong hợp đồng. Mỗi giá trị chỉ xuất hiện một lần trong cùng một câu."""
    found: list[tuple[int, int, KeyTerm]] = []
    for order, page in enumerate(pages):
        taken = bytearray(len(page.text))
        for kind, pattern in _COMPILED.items():
            for match in pattern.finditer(page.text):
                start, end = match.span()
                if any(taken[start:end]):
                    continue
                taken[start:end] = b"\x01" * (end - start)
                value = " ".join(match.group().split())
                term = KeyTerm(kind=kind, value=value, source=around(page, start, end))
                found.append((order, start, term))
    found.sort(key=lambda item: item[:2])
    unique: dict[tuple[str, str, str], KeyTerm] = {}
    for _, _, term in found:
        unique.setdefault((term.kind, term.value.casefold(), term.source.text), term)
    return list(unique.values())[:MAX_TERMS]

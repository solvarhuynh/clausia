import time
import unicodedata

import pytest

from clausia.ingest.reader import read_pages
from clausia.retrieval.bm25 import tokenize
from clausia.review.checklist import review
from clausia.review.compare import compare
from clausia.review.terms import key_terms
from clausia.review.text import sentences
from clausia.types import SourcePage

ENGLISH = """Fees. Client pays US$1,200.50 per month, and interest of 1.5% on late amounts.

Term. This Agreement starts on January 5, 2026 and shall automatically
renew for successive one year terms. Either party may terminate this Agreement without
cause upon thirty (30) days' notice."""

VIETNAMESE = """Điều 3. Bên B được thanh toán 25 triệu đồng trong 10 ngày làm việc.
Hợp đồng có hiệu lực từ ngày 1 tháng 5 năm 2026.

Điều 7. Mức phạt vi phạm là 8% giá trị hợp đồng. Bên A có quyền đơn phương chấm dứt hợp đồng."""


def pages(*texts):
    return [SourcePage(text, number) for number, text in enumerate(texts, 1)]


def check_offsets(passages, source):
    for p in passages:
        assert source[p.page_number - 1].text[p.start : p.end] == p.text and p.text


def test_checklist_finds_wording_across_line_breaks_and_keeps_offsets():
    source = pages("Nothing here.", ENGLISH)
    items = {item.id: item for item in review(source)}
    assert "automatically\nrenew" in items["renewal"].matches[0].text
    assert "without\ncause" in items["termination"].matches[0].text
    assert items["insurance"].matches == []
    for item in items.values():
        check_offsets(item.matches, source)


def test_checklist_reads_vietnamese():
    items = {item.id: bool(item.matches) for item in review(pages(VIETNAMESE))}
    assert items["penalty"] and items["termination"]
    assert not items["exclusivity"]


def test_non_exclusive_is_not_exclusive():
    text = "Licensor grants a non-exclusive licence."
    assert not next(i for i in review(pages(text)) if i.id == "exclusivity").matches


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            ENGLISH,
            [
                ("money", "US$1,200.50"),
                ("percent", "1.5%"),
                ("date", "January 5, 2026"),
                ("duration", "one year"),
                ("duration", "thirty (30) days"),
            ],
        ),
        (
            VIETNAMESE,
            [
                ("money", "25 triệu đồng"),
                ("duration", "10 ngày làm việc"),
                ("date", "ngày 1 tháng 5 năm 2026"),
                ("percent", "8%"),
            ],
        ),
    ],
)
def test_key_terms(text, expected):
    source = pages(text)
    terms = key_terms(source)
    assert sorted((t.kind, t.value) for t in terms) == sorted(expected)
    check_offsets([t.source for t in terms], source)
    assert all(t.value in " ".join(t.source.text.split()) for t in terms)


def test_compound_number_words_are_kept_whole():
    text = "Pay within seventy-five (75) days, or one hundred and twenty days if late."
    assert [t.value for t in key_terms(pages(text))] == [
        "seventy-five (75) days",
        "one hundred and twenty days",
    ]


def test_sentences_cover_every_word():
    source = pages(ENGLISH + "\n\nSection 9.1 applies.")
    found = list(sentences(source[0]))
    check_offsets(found, source)
    assert " ".join(s.text for s in found).split() == source[0].text.split()
    assert found[-1].text == "Section 9.1 applies."


def test_compare_reports_one_number_and_ignores_line_breaks():
    old = pages("Rent is due monthly. Notice is thirty (30) days in writing. Pets are allowed.")
    new = pages("Rent is\ndue monthly. Notice is sixty (60) days in writing. A deposit applies.")
    changes = compare(old, new)
    assert [c.kind for c in changes] == ["changed", "removed", "added"]
    assert "thirty" in changes[0].before.text and "sixty" in changes[0].after.text
    assert changes[1].before.text == "Pets are allowed."
    assert changes[2].after.text == "A deposit applies."
    assert compare(old, old) == []


def test_decomposed_vietnamese_is_read_like_typed_text():
    data = unicodedata.normalize("NFD", "Chấm dứt hợp đồng").encode()
    (page,) = read_pages("c.txt", data)
    assert tokenize(page.text) == ["chấm", "dứt", "hợp", "đồng"]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Hiệu lực từ tháng 5 năm 2026.", [("date", "tháng 5 năm 2026")]),
        ("Thanh toán trong Quý 1 năm 2026.", []),
        ("Ký 2026-05-01, hết hạn 01.05.2027.", [("date", "2026-05-01"), ("date", "01.05.2027")]),
        ("Báo trước ba mươi (30) ngày.", [("duration", "ba mươi (30) ngày")]),
        ("Thời hạn hai (02) năm.", [("duration", "hai (02) năm")]),
        (
            "Giá 5.000.000đ, phạt 8 phần trăm.",
            [("money", "5.000.000đ"), ("percent", "8 phần trăm")],
        ),
        # Trong một câu, thứ tự theo vị trí chứ không theo loại.
        ("Sau 12 tháng trả $5.", [("duration", "12 tháng"), ("money", "$5")]),
    ],
)
def test_vietnamese_terms_in_reading_order(text, expected):
    source = pages(text)
    terms = key_terms(source)
    assert [(t.kind, t.value) for t in terms] == expected
    check_offsets([t.source for t in terms], source)


def test_both_tone_placements_are_the_same_word():
    assert tokenize("Toà án, thoả thuận, huỷ") == tokenize("Tòa án, thỏa thuận, hủy")
    items = {item.id: item.matches for item in review(pages("Do Toà án nhân dân xử."))}
    assert items["dispute"]


def test_inserted_sentence_does_not_shift_the_pairs():
    old = "Rent is ten dollars each month. Notice is thirty days in writing."
    new = "Pets are allowed. Rent is nine dollars each month. Notice is sixty days in writing."
    changes = compare(pages(old), pages(new))
    assert [c.kind for c in changes] == ["added", "changed", "changed"]
    assert "ten" in changes[1].before.text and "nine" in changes[1].after.text


def test_dot_leaders_are_not_sentences():
    assert compare(pages("Fees . . . . . 3"), pages("Fees . . . 3")) == []


@pytest.mark.parametrize("text", ["1," * 100_000, "$1 a. " * 20_000], ids=["dãy số", "số tiền"])
def test_many_numbers_do_not_hang(text):
    started = time.perf_counter()
    key_terms(pages(text))
    # Bản cũ mất hơn 30 giây với một phần của dữ liệu này.
    assert time.perf_counter() - started < 10


@pytest.mark.parametrize(
    "text, value",
    [
        ("Client will pay a monthly fee of SGD 4,500.", "SGD 4,500"),
        ("The deposit is S$1,200 per unit.", "S$1,200"),
        ("The price is 300,000 JPY.", "300,000 JPY"),
        ("The cap is US$2 million.", "US$2 million"),
    ],
)
def test_money_in_other_currencies_keeps_its_unit(text, value):
    terms = key_terms([SourcePage(text, None)])
    assert [(term.kind, term.value) for term in terms] == [("money", value)]

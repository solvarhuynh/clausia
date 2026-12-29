import pytest

from clausia.ingest.chunking import WORD
from clausia.ingest.clauses import split_clauses
from clausia.types import SourcePage

CONTRACT = """MASTER AGREEMENT
This agreement is made between A and B.
1. Definitions
Terms have the meanings below.
2. Term and Termination
2.1 Term. This agreement lasts one year.
2.2 Notice. Either party may terminate on
30 days after receipt of written notice.
Section 3 Governing Law
Delaware law applies.
ARTICLE IV CONFIDENTIALITY
Each party keeps information secret.
"""


def test_each_heading_starts_a_passage():
    starts = [p.text.splitlines()[0] for p in split_clauses([SourcePage(CONTRACT, 1)])]
    assert starts == [
        "MASTER AGREEMENT",
        "1. Definitions",
        "2. Term and Termination",
        "2.1 Term. This agreement lasts one year.",
        "2.2 Notice. Either party may terminate on",
        "Section 3 Governing Law",
        "ARTICLE IV CONFIDENTIALITY",
    ]


def test_wrapped_line_starting_with_a_number_is_not_a_heading():
    notice = next(p for p in split_clauses([SourcePage(CONTRACT, 1)]) if "2.2" in p.text)
    assert notice.text.endswith("30 days after receipt of written notice.")


@pytest.mark.parametrize("max_words", [5, 40, 150])
def test_offsets_are_exact_and_no_word_is_lost(max_words):
    body = "9. Payment\n" + " ".join(f"w{i}" for i in range(330))
    pages = [SourcePage("  \n" + CONTRACT + body + "\n ", 1), SourcePage(body, 2)]
    passages = split_clauses(pages, max_words=max_words)
    for page in pages:
        mine = [p for p in passages if p.page_number == page.number]
        covered = set()
        for passage in mine:
            assert passage.text == passage.text.strip()
            assert page.text[passage.start : passage.end] == passage.text
            assert 1 <= len(WORD.findall(passage.text)) <= max_words
            covered.update(range(passage.start, passage.end))
        assert all(set(range(*w.span())) <= covered for w in WORD.finditer(page.text))
    assert [(p.page_number, p.start) for p in passages] == sorted(
        (p.page_number, p.start) for p in passages
    )


def test_text_without_headings_or_words():
    assert [p.text for p in split_clauses([SourcePage("Just one line.", None)])] == [
        "Just one line."
    ]
    assert split_clauses([SourcePage(" \n -- \n", 1), SourcePage("", 2)]) == []

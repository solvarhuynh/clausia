import json
from functools import partial

import pytest

from clausia.evaluation import cuad
from clausia.evaluation.chunking import CONFIGS, DEFAULT, WordBudget
from clausia.evaluation.misses import find_misses
from clausia.evaluation.ranking import bootstrap_ci, categories, difference
from clausia.ingest.chunking import WORD, split_passages
from clausia.ingest.clauses import split_clauses
from clausia.retrieval.bm25 import BM25Index
from clausia.types import SourcePage


def rows(values):
    return [
        {"contract": f"c{i}", "category": "Insurance", "hit_rate": value}
        for i, value in enumerate(values)
    ]


def test_paired_difference_is_certain_when_every_query_improves_equally():
    # Từng lần chạy dao động mạnh giữa các hợp đồng, nhưng hiệu trên từng truy vấn luôn là 0,1.
    old = [i / 20 for i in range(10)]
    mean, low, high = difference(rows([v + 0.1 for v in old]), rows(old), "hit_rate")
    assert (mean, low, high) == pytest.approx((0.1, 0.1, 0.1))
    with pytest.raises(ValueError):
        difference(rows(old), rows(old[:-1]), "hit_rate")


def test_bootstrap_needs_data():
    with pytest.raises(ValueError):
        bootstrap_ci({"a": []})


def test_categories_are_sorted_best_first():
    table = [{"category": c, "hit_rate": v} for c, v in (("A", 0.0), ("B", 1.0), ("A", 1.0))]
    assert categories(table) == [("B", 1, 1.0), ("A", 2, 0.5)]


def test_word_budget_gives_every_chunker_the_same_number_of_words():
    page = SourcePage("\n\n".join(f"notice {i} " + "word " * 30 for i in range(20)), 1)
    index = WordBudget(BM25Index(split_passages([page])), words=50)
    hits = index.search("notice", 20)
    assert sum(len(WORD.findall(hit.text)) for hit in hits) == 50
    assert all(page.text[hit.start : hit.end] == hit.text for hit in hits)


def test_default_config_is_the_chunker_used_by_the_api():
    page = SourcePage(" ".join(f"w{i}" for i in range(500)), None)
    assert CONFIGS[DEFAULT]([page]) == split_passages([page])


def test_misses_report_the_rank_of_the_first_correct_passage(tmp_path):
    text = (
        "Insurance insurance insurance.\n\nInsurance is described here.\n\nCoverage of one million."
    )
    question = 'related to "Insurance" that should be reviewed. Details: Is there insurance?'

    def qa(answer):
        return {
            "id": answer,
            "question": question,
            "answers": [{"text": answer, "answer_start": text.index(answer)}],
        }

    qas = [qa("Insurance is described here."), qa("Coverage of one million.")]
    data = {"data": [{"title": "a", "paragraphs": [{"context": text, "qas": qas}]}]}
    path = tmp_path / "cuad.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    ranked_low, never_ranked = find_misses(cuad.load(path), k=1)
    assert ranked_low.rank == 2 and never_ranked.rank is None


VIETNAMESE = """HỢP ĐỒNG DỊCH VỤ
Điều 1. Nội dung công việc
Bên B thực hiện theo quy định tại
Điều 5 Hợp đồng này và phụ lục kèm theo.
ĐIỀU 2: THANH TOÁN
2.1 Giá trị hợp đồng là 5.000.000 đồng.
2.2. Bên A trả trong vòng
30 ngày kể từ ngày nhận hóa đơn.
"""


def test_vietnamese_headings_and_wrapped_references():
    starts = [p.text.splitlines()[0] for p in split_clauses([SourcePage(VIETNAMESE, 1)])]
    assert starts == [
        "HỢP ĐỒNG DỊCH VỤ",
        "Điều 1. Nội dung công việc",
        "ĐIỀU 2: THANH TOÁN",
        "2.1 Giá trị hợp đồng là 5.000.000 đồng.",
        "2.2. Bên A trả trong vòng",
    ]


def test_wrapped_english_reference_does_not_start_a_clause():
    text = "7. Notice\nNotice is given under\nSection 4 of this Agreement at\n2.5 times the fee."
    assert len(split_clauses([SourcePage(text, 1)])) == 1


def test_clause_size_must_be_positive():
    with pytest.raises(ValueError):
        partial(split_clauses, max_words=0)([])

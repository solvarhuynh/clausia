import json

import pytest

from clausia.evaluation import acord, cuad
from clausia.evaluation.metrics import Span, is_relevant, ndcg, reciprocal_rank, span_recall
from clausia.ingest.chunking import split_passages
from clausia.types import Passage, SourcePage


def passage(start, end, page=None):
    return Passage(text="x" * (end - start), start=start, end=end, page_number=page)


def test_long_clause_is_relevant_even_when_no_passage_contains_it():
    clause = [Span(None, 0, 1000)]
    assert is_relevant(passage(200, 400), clause)
    assert not is_relevant(passage(950, 1200), clause)
    assert not is_relevant(passage(200, 400, page=1), clause)


def test_metrics_match_hand_calculation():
    assert reciprocal_rank([False, True, True]) == 0.5
    assert reciprocal_rank([False]) == 0
    # DCG = 1/log2(3); IDCG với hai đoạn liên quan = 1 + 1/log2(3)
    assert ndcg([False, True], total_relevant=2, k=2) == pytest.approx(0.6309 / 1.6309, abs=1e-4)
    # Hai đoạn chồng nhau chỉ được tính phần chung một lần.
    assert span_recall([passage(0, 60), passage(40, 80)], [Span(None, 0, 100)]) == 0.8


def test_passages_cover_every_word_with_exact_offsets():
    text = "  Một hai.\n\n" + " ".join(f"w{i}" for i in range(250)) + "  \n"
    passages = split_passages([SourcePage(text, 3)], window=100, stride=80)
    assert all(text[p.start : p.end] == p.text and p.page_number == 3 for p in passages)
    assert {w for p in passages for w in p.text.split()} == set(text.split())
    with pytest.raises(ValueError):
        split_passages([SourcePage(text, 3)], window=50, stride=60)


def write_cuad(path, texts):
    question = (
        'Highlight the parts (if any) of this contract related to "Governing Law" that should'
        " be reviewed by a lawyer. Details: Which state's law governs?"
    )
    data = [
        {
            "title": title,
            "paragraphs": [
                {
                    "context": text,
                    "qas": [
                        {
                            "id": title,
                            "question": question,
                            "answers": [{"text": text[:20], "answer_start": 0}],
                        }
                    ],
                }
            ],
        }
        for title, text in texts.items()
    ]
    path.write_text(json.dumps({"data": data}), encoding="utf-8")


def test_near_duplicate_contracts_share_a_split(tmp_path):
    shared = "Governing law is the law of Delaware. " + " ".join(f"term{i}" for i in range(200))
    texts = {f"copy {i}": f"{shared} signed {i}" for i in range(8)}
    texts |= {f"other {i}": " ".join(f"o{i}x{j}" for j in range(200)) for i in range(40)}
    write_cuad(tmp_path / "cuad.json", texts)
    contracts = cuad.load(tmp_path / "cuad.json")
    splits = cuad.assign_splits(contracts)
    assert len({splits[f"copy {i}"] for i in range(8)}) == 1
    assert set(splits) == set(texts) and set(splits.values()) == set(cuad.SPLITS)
    assert splits == cuad.assign_splits(contracts[::-1])


def test_cuad_evaluation_reports_by_category(tmp_path):
    write_cuad(tmp_path / "cuad.json", {"a": "Governing law is Delaware law."})
    report = cuad.evaluate(cuad.load(tmp_path / "cuad.json"), k=5)
    assert report["overall"]["hit_rate"] == report["overall"]["span_recall"] == 1
    assert report["by_category"]["Governing Law"]["queries"] == 1


def test_acord_loader_handles_quoted_ids(tmp_path):
    (tmp_path / "documents").mkdir()
    (tmp_path / "annotations" / "qrels").mkdir(parents=True)
    query = '"as is" clause'
    (tmp_path / "documents/corpus.jsonl").write_text('{"_id": "c1", "text": "As is."}\n')
    (tmp_path / "annotations/queries.jsonl").write_text(json.dumps({"_id": query, "text": query}))
    (tmp_path / "annotations/qrels/test.tsv").write_text(
        'query-id\tcorpus-id\tscore\n"""as is"" clause"\tc1\t3\n'
    )
    data = acord.load("test", tmp_path)
    assert data.qrels == {query: {"c1": 3}} and data.queries == {query: query}

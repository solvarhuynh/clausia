import pytest

from clausia.retrieval.fusion import HybridRetriever, reciprocal_rank_fusion
from clausia.retrieval.rerank import RerankRetriever
from clausia.types import Passage


def make(name, page=None):
    start = ord(name[0]) * 10
    return Passage(text=name, start=start, end=start + len(name), page_number=page)


A, B, C, D = map(make, "ABCD")


class Fixed:
    def __init__(self, *passages):
        self.passages = list(passages)
        self.limits = []

    def search(self, query, limit):
        self.limits.append(limit)
        return self.passages[:limit]


def names(passages):
    return [p.text for p in passages]


def test_rrf_rewards_agreement():
    # A = 1/61, B = 1/62 + 1/61, C = 1/62
    assert names(reciprocal_rank_fusion([[A, B], [B, C]], limit=3)) == ["B", "A", "C"]


def test_rrf_constant_controls_weight_of_top_ranks():
    rankings = [[A, B, C], [D, B, C]]
    assert names(reciprocal_rank_fusion(rankings, limit=1, k=60)) == ["B"]
    # k = 0: A và D được 1, B được 1/2 + 1/2 = 1. Bằng điểm thì giữ thứ tự gặp trước.
    assert names(reciprocal_rank_fusion(rankings, limit=4, k=0)) == ["A", "B", "D", "C"]


def test_rrf_merges_equal_locations_only():
    copy = Passage(**A.model_dump())
    assert len(reciprocal_rank_fusion([[A], [copy]], limit=5)) == 1
    assert len(reciprocal_rank_fusion([[make("A", 1)], [make("A", 2)]], limit=5)) == 2
    assert reciprocal_rank_fusion([[], []], limit=5) == []


@pytest.mark.parametrize(("limit", "expected"), [(1, 3), (4, 4)])
def test_hybrid_asks_for_enough_candidates(limit, expected):
    first, second = Fixed(A, B, C), Fixed(B, D)
    result = HybridRetriever([first, second], candidates=3).search("q", limit)
    assert first.limits == second.limits == [expected]
    assert result[0].text == "B" and len(result) == limit


def test_reranker_can_promote_a_low_candidate():
    calls = []

    def score(query, texts):
        calls.append((query, list(texts)))
        return [{"A": 0.1, "B": -2.0, "C": 0.9}[text] for text in texts]

    base = Fixed(A, B, C, D)
    result = RerankRetriever(base, score, candidates=3).search("q", 2)
    assert names(result) == ["C", "A"]
    assert base.limits == [3] and calls == [("q", ["A", "B", "C"])]


def test_reranker_keeps_order_on_ties_and_skips_empty_input():
    assert names(RerankRetriever(Fixed(A, B), lambda q, t: [1.0] * len(t)).search("q", 2)) == [
        "A",
        "B",
    ]

    def fail(query, texts):
        raise AssertionError("không được gọi model khi không có ứng viên")

    assert RerankRetriever(Fixed(), fail).search("q", 2) == []

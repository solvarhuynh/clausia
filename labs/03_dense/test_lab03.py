import numpy as np
import pytest

from clausia.retrieval.dense import DenseIndex, mean_pool
from clausia.types import Passage

VECTORS = {
    "law": [10.0, 0.0],
    "law again": [3.0, 0.0],
    "notice": [0.0, 1.0],
    "mixed": [1.0, 1.0],
    "opposite": [-1.0, 0.0],
    "q law": [0.1, 0.0],
    "q notice": [0.0, 5.0],
}


def make_passages(*texts):
    return [
        Passage(text=text, start=i * 100, end=i * 100 + len(text), page_number=None)
        for i, text in enumerate(texts)
    ]


class Embedder:
    def __init__(self):
        self.calls = []

    def __call__(self, texts):
        self.calls.append(list(texts))
        return np.array([VECTORS[text] for text in texts])


def test_mean_pool_ignores_padding():
    hidden = np.array([[[1.0, 3.0], [3.0, 5.0], [99.0, 99.0]]])
    np.testing.assert_allclose(mean_pool(hidden, np.array([[1, 1, 0]])), [[2.0, 4.0]])


def test_mean_pool_of_empty_row_is_finite():
    assert np.isfinite(mean_pool(np.ones((1, 2, 3)), np.zeros((1, 2)))).all()


def test_ranks_by_direction_and_keeps_source_order_on_ties():
    index = DenseIndex(make_passages("notice", "mixed", "law", "law again", "opposite"), Embedder())
    assert [p.text for p in index.search("q law", 3)] == ["law", "law again", "mixed"]
    assert [p.text for p in index.search("q notice", 1)] == ["notice"]


def test_passages_are_embedded_once():
    embed = Embedder()
    index = DenseIndex(make_passages("law", "notice"), embed)
    index.search("q law", 1)
    index.search("q notice", 1)
    assert [text for call in embed.calls for text in call].count("law") == 1


def test_query_can_use_its_own_encoder():
    index = DenseIndex(
        make_passages("law", "notice"), Embedder(), embed_query=lambda texts: np.array([[0.0, 1.0]])
    )
    assert index.search("anything", 1)[0].text == "notice"


def test_empty_contract_and_blank_query():
    assert DenseIndex([], Embedder()).search("q law", 5) == []
    with pytest.raises(ValueError):
        DenseIndex(make_passages("law"), Embedder()).search(" ?! ", 5)

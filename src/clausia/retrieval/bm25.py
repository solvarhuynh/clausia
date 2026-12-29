"""Xếp hạng đoạn bằng BM25 trong phạm vi một tập đoạn."""

import math
import unicodedata
from collections import Counter

from clausia.ingest.chunking import WORD
from clausia.types import Passage

K1 = 1.2
B = 0.75


# "toà" và "tòa" là hai cách đặt dấu của cùng một từ, và hợp đồng dùng lẫn cả hai.
_TONES = dict(
    zip(
        "oà oá oả oã oạ oè oé oẻ oẽ oẹ uỳ uý uỷ uỹ uỵ".split(),
        "òa óa ỏa õa ọa òe óe ỏe õe ọe ùy úy ủy ũy ụy".split(),
        strict=True,
    )
)


def tokenize(text: str) -> list[str]:
    """Truy vấn có thể được dán ở dạng tách dấu, nên cũng phải đưa về NFC như hợp đồng."""
    words = (word.casefold() for word in WORD.findall(unicodedata.normalize("NFC", text)))
    return [word[:-2] + _TONES.get(word[-2:], word[-2:]) for word in words]


class BM25Index:
    """Đếm từ một lần khi tạo, sau đó trả lời được nhiều truy vấn."""

    def __init__(self, passages: list[Passage]) -> None:
        self.passages = passages
        self._counts = [Counter(tokenize(passage.text)) for passage in passages]
        self._lengths = [counts.total() for counts in self._counts]
        self._average = sum(self._lengths) / len(passages) if passages else 0.0
        self._frequency = Counter(term for counts in self._counts for term in counts)

    def _idf(self, term: str) -> float:
        frequency = self._frequency[term]
        return math.log1p((len(self.passages) - frequency + 0.5) / (frequency + 0.5))

    def search(self, query: str, limit: int) -> list[Passage]:
        terms = sorted(set(tokenize(query)))
        if not terms:
            raise ValueError("Hãy nhập từ khóa chứa chữ hoặc số.")
        weights = {term: self._idf(term) for term in terms if term in self._frequency}
        ranked = []
        for passage, counts, length in zip(self.passages, self._counts, self._lengths, strict=True):
            norm = K1 * (1 - B + B * length / self._average)
            score = sum(
                weight * counts[term] * (K1 + 1) / (counts[term] + norm)
                for term, weight in weights.items()
            )
            if score > 0:
                ranked.append((score, passage))
        # sort ổn định: khi bằng điểm, đoạn đứng trước trong hợp đồng xếp trước.
        ranked.sort(key=lambda item: item[0], reverse=True)
        return [passage for _, passage in ranked[:limit]]

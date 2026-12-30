"""In các truy vấn CUAD mà top-k không có đoạn đúng, để đọc và gắn nhãn nguyên nhân.

Ví dụ: `python -m clausia.evaluation.misses --count 20 --seed 0`. CUAD là hợp đồng công khai; đừng
dùng cách in này với hợp đồng của khách.
"""

import argparse
import random
from pathlib import Path
from typing import NamedTuple

from clausia.evaluation import cuad
from clausia.evaluation.metrics import is_relevant
from clausia.ingest.chunking import split_passages
from clausia.retrieval.bm25 import BM25Index
from clausia.types import Passage, SourcePage


class Miss(NamedTuple):
    contract: str
    category: str
    answers: list[str]
    rank: int | None
    """Hạng của đoạn đúng đầu tiên trong cả hợp đồng. None nghĩa là không đoạn đúng nào có điểm."""
    top: list[Passage]


def find_misses(contracts: list[cuad.Contract], k: int = 5) -> list[Miss]:
    misses = []
    for contract in contracts:
        passages = split_passages([SourcePage(contract.text, None)])
        index = BM25Index(passages)
        for query in contract.queries:
            if not query.spans:
                continue
            ranked = index.search(query.category, len(passages))
            hits = (i for i, p in enumerate(ranked, 1) if is_relevant(p, query.spans))
            rank = next(hits, None)
            if rank is None or rank > k:
                answers = [contract.text[s.start : s.end] for s in query.spans]
                misses.append(Miss(contract.title, query.category, answers, rank, ranked[:k]))
    return misses


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=cuad.DATASET)
    parser.add_argument("--split", choices=("train", "validation"), default="validation")
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--count", type=int, default=20)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    contracts = cuad.load(args.data)
    splits = cuad.assign_splits(contracts)
    misses = find_misses([c for c in contracts if splits[c.title] == args.split], args.k)
    unscored = sum(miss.rank is None for miss in misses)
    print(
        f"{len(misses)} truy vấn trượt; {unscored} không có đoạn đúng nào chứa từ của truy vấn.\n"
    )

    def short(text: str) -> str:
        text = " ".join(text.split())
        return text if len(text) <= 300 else text[:300] + "…"

    chosen = random.Random(args.seed).sample(misses, min(args.count, len(misses)))
    for number, miss in enumerate(chosen, 1):
        print(f"## {number}. {miss.category} — {miss.contract[:60]}")
        print(f"hạng của đoạn đúng: {miss.rank or 'không có'}; số đáp án: {len(miss.answers)}")
        print(f"đáp án: {short(miss.answers[0])}")
        print(f"top 1: {short(miss.top[0].text) if miss.top else '(không trả đoạn nào)'}\n")


if __name__ == "__main__":
    main()

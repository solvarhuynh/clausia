"""So các cách chia đoạn trên CUAD, ở cùng k và ở cùng số từ gửi cho LLM.

So ở cùng k thì đoạn dài luôn có lợi: năm đoạn 400 từ chứa nhiều chữ hơn năm đoạn 50 từ. Bảng thứ
hai cho mỗi cấu hình đúng một ngân sách từ, nên chỉ còn khác nhau ở chỗ chọn chữ nào.
"""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
from statistics import fmean

from clausia.evaluation import cuad
from clausia.evaluation.ranking import difference
from clausia.ingest.chunking import STRIDE_WORDS, WINDOW_WORDS, WORD, split_passages
from clausia.ingest.clauses import split_clauses
from clausia.retrieval.base import Retriever
from clausia.retrieval.bm25 import BM25Index
from clausia.types import Passage

K = 5
BUDGET = 500
CANDIDATES = 100

CONFIGS = {
    f"cửa sổ {window}, chồng {overlap}%": partial(
        split_passages, window=window, stride=window - window * overlap // 100
    )
    for window in (50, 100, 200, 400)
    for overlap in (0, 20, 50)
} | {f"điều khoản, tối đa {n}": partial(split_clauses, max_words=n) for n in (75, 150, 300, 600)}
DEFAULT = f"cửa sổ {WINDOW_WORDS}, chồng {100 - 100 * STRIDE_WORDS // WINDOW_WORDS}%"


class WordBudget:
    """Lấy đoạn theo thứ hạng tới khi đủ `words` từ, cắt ngắn đoạn cuối cho vừa."""

    def __init__(self, base: Retriever, words: int) -> None:
        self.base = base
        self.words = words

    def search(self, query: str, limit: int) -> list[Passage]:
        taken: list[Passage] = []
        left = self.words
        for passage in self.base.search(query, limit):
            words = list(WORD.finditer(passage.text))
            if len(words) > left:
                text = passage.text[: words[left - 1].end()]
                end = passage.start + len(text)
                passage = passage.model_copy(update={"text": text, "end": end})
            taken.append(passage)
            left -= len(words)
            if left <= 0:
                break
        return taken


class Counted:
    """Ghi số từ của mỗi lần trả kết quả, tức là số từ LLM sẽ phải đọc."""

    def __init__(self, base: Retriever, log: list[int]) -> None:
        self.base = base
        self.log = log

    def search(self, query: str, limit: int) -> list[Passage]:
        hits = self.base.search(query, limit)
        self.log.append(sum(len(WORD.findall(hit.text)) for hit in hits))
        return hits


def measure(name: str, contracts: list[cuad.Contract]) -> dict:
    sent: list[int] = []
    chunker = CONFIGS[name]
    top = cuad.evaluate(contracts, K, chunker=chunker, build=lambda p: Counted(BM25Index(p), sent))
    same = cuad.evaluate(
        contracts, CANDIDATES, chunker=chunker, build=lambda p: WordBudget(BM25Index(p), BUDGET)
    )
    return {
        "name": name,
        "passages": top["passages"],
        "words": round(fmean(sent)),
        "top": top["overall"],
        "budget": same["overall"],
        "top_rows": top["queries"],
        "budget_rows": same["queries"],
    }


_contracts: list[cuad.Contract] = []


def _share(contracts: list[cuad.Contract]) -> None:
    _contracts.extend(contracts)


def _run(name: str) -> dict:
    return measure(name, _contracts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=cuad.DATASET)
    parser.add_argument("--split", choices=("train", "validation"), default="validation")
    parser.add_argument(
        "--workers", type=int, default=4, help="Mỗi tiến trình cần khoảng 0,2 GB RAM"
    )
    parser.add_argument("--save", type=Path, default=Path("runs/chunking.json"))
    args = parser.parse_args()
    contracts = cuad.load(args.data)
    splits = cuad.assign_splits(contracts)
    selected = [c for c in contracts if splits[c.title] == args.split]
    with ProcessPoolExecutor(args.workers, initializer=_share, initargs=(selected,)) as pool:
        reports = {report["name"]: report for report in pool.map(_run, CONFIGS)}

    base = reports[DEFAULT]
    print(f"{len(selected)} hợp đồng {args.split}. Mốc: {DEFAULT}. Hiệu kèm khoảng tin cậy 95%.\n")
    print(
        f"| Cấu hình | Đoạn | Từ ở top {K} | Hit@{K} | MRR@{K} | Span recall@{K} "
        f"| Span recall, {BUDGET} từ | Hiệu so với mốc, {BUDGET} từ |"
    )
    print("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for name, report in reports.items():
        top, same = report["top"], report["budget"]
        gap = "–"
        if name != DEFAULT:
            mean, low, high = difference(report["budget_rows"], base["budget_rows"], "span_recall")
            gap = f"{mean:+.3f} ({low:+.3f}; {high:+.3f})"
        print(
            f"| {name} | {report['passages']} | {report['words']} | {top['hit_rate']:.3f} "
            f"| {top['mrr']:.3f} | {top['span_recall']:.3f} | {same['span_recall']:.3f} | {gap} |"
        )
    args.save.parent.mkdir(parents=True, exist_ok=True)
    args.save.write_text(json.dumps(reports, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()

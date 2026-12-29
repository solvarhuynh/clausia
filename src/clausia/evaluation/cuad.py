"""Đo truy xuất trên CUAD: với mỗi hợp đồng, tìm lại đoạn mà chuyên gia đã đánh dấu.

Nhãn CUAD tính theo văn bản trong JSON, nên kết quả không nói gì về số trang PDF.
"""

import argparse
import hashlib
import json
import re
import time
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

from clausia.evaluation.metrics import Span, is_relevant, ndcg, reciprocal_rank, span_recall
from clausia.ingest.chunking import split_passages
from clausia.retrieval.base import Retriever
from clausia.retrieval.bm25 import BM25Index, tokenize
from clausia.types import Passage, SourcePage

DATASET = Path("data/raw/datasets/cuad/annotations/squad_annotations.json")
SPLITS = ("train", "validation", "test")
QUESTION = re.compile(r'related to "(.+?)" that should.*?Details: ?(.*)', re.DOTALL)
METRICS = ("hit_rate", "mrr", "ndcg", "span_recall")
SHINGLE_WORDS = 8
SKETCH_SIZE = 256
NEAR_DUPLICATE = 0.5


class Query(NamedTuple):
    category: str
    details: str
    spans: list[Span]


class Contract(NamedTuple):
    title: str
    text: str
    queries: list[Query]


def load(path: Path = DATASET) -> list[Contract]:
    contracts = []
    for item in json.loads(path.read_text(encoding="utf-8"))["data"]:
        (paragraph,) = item["paragraphs"]
        text = paragraph["context"]
        queries = []
        for qa in paragraph["qas"]:
            match = QUESTION.search(qa["question"])
            if match is None:
                raise ValueError(f"Câu hỏi CUAD có dạng lạ: {qa['id']}")
            spans = []
            for answer in qa["answers"]:
                start = answer["answer_start"]
                if not text.startswith(answer["text"], start):
                    raise ValueError(f"Nhãn lệch vị trí: {qa['id']}")
                spans.append(Span(None, start, start + len(answer["text"])))
            queries.append(Query(match[1], match[2].strip(), spans))
        contracts.append(Contract(item["title"], text, queries))
    return contracts


def _sketch(text: str) -> frozenset[int]:
    """Bottom-k sketch của tập shingle, đủ để ước lượng Jaccard giữa hai hợp đồng."""
    words = tokenize(text)
    shingles = {
        " ".join(words[i : i + SHINGLE_WORDS])
        for i in range(max(1, len(words) - SHINGLE_WORDS + 1))
    }
    hashes = (
        int.from_bytes(hashlib.blake2b(s.encode(), digest_size=8).digest(), "big") for s in shingles
    )
    return frozenset(sorted(hashes)[:SKETCH_SIZE])


def _similarity(a: frozenset[int], b: frozenset[int]) -> float:
    union = sorted(a | b)[:SKETCH_SIZE]
    return sum(h in a and h in b for h in union) / len(union)


def assign_splits(contracts: list[Contract]) -> dict[str, str]:
    """Chia 60/20/20 theo hợp đồng; các hợp đồng gần trùng luôn vào cùng một tập.

    Phép chia chỉ phụ thuộc vào tên và nội dung, nên lần chạy nào cũng cho cùng kết quả.
    """
    parent = list(range(len(contracts)))

    def find(i: int) -> int:
        while parent[i] != i:
            i = parent[i]
        return i

    sketches = [_sketch(contract.text) for contract in contracts]
    # Chỉ so các cặp có chung ít nhất một hash; cặp không chung hash nào có Jaccard gần 0.
    owners: dict[int, list[int]] = defaultdict(list)
    for i, sketch in enumerate(sketches):
        for value in sketch:
            owners[value].append(i)
    pairs = {(a, b) for ids in owners.values() for a in ids for b in ids if a < b}
    for a, b in sorted(pairs):
        if _similarity(sketches[a], sketches[b]) >= NEAR_DUPLICATE:
            first, second = sorted((find(a), find(b)))
            parent[second] = first

    names: dict[int, str] = {}
    for i, contract in enumerate(contracts):
        root = find(i)
        names[root] = min(names.get(root, contract.title), contract.title)
    result = {}
    for i, contract in enumerate(contracts):
        bucket = int(hashlib.sha256(names[find(i)].encode()).hexdigest(), 16) % 10
        result[contract.title] = SPLITS[0] if bucket < 6 else SPLITS[1] if bucket < 8 else SPLITS[2]
    return result


def evaluate(
    contracts: list[Contract],
    k: int = 5,
    query_style: str = "category",
    chunker: Callable[[list[SourcePage]], list[Passage]] = split_passages,
    build: Callable[[list[Passage]], Retriever] = BM25Index,
) -> dict:
    """Trung bình trên các cặp (hợp đồng, loại điều khoản) có đáp án.

    `category` dùng tên điều khoản, giống người gõ từ khóa. `details` dùng câu mô tả của
    CUAD, giống một câu hỏi tự nhiên.
    """
    rows: list[dict] = []
    unanswerable = with_results = passages_total = 0
    seconds = []
    for contract in contracts:
        passages = chunker([SourcePage(contract.text, None)])
        passages_total += len(passages)
        retriever = build(passages)
        for query in contract.queries:
            text = query.category if query_style == "category" else query.details
            started = time.perf_counter()
            hits = retriever.search(text, k)
            seconds.append(time.perf_counter() - started)
            if not query.spans:
                unanswerable += 1
                with_results += bool(hits)
                continue
            relevance = [is_relevant(hit, query.spans) for hit in hits]
            total = sum(is_relevant(passage, query.spans) for passage in passages)
            rows.append(
                {
                    "contract": contract.title,
                    "category": query.category,
                    "hit_rate": float(any(relevance)),
                    "mrr": reciprocal_rank(relevance),
                    "ndcg": ndcg(relevance, total, k),
                    "span_recall": span_recall(hits, query.spans),
                }
            )

    seconds.sort()
    categories = sorted({row["category"] for row in rows})
    return {
        "k": k,
        "query_style": query_style,
        "contracts": len(contracts),
        "passages": passages_total,
        "overall": _summary(rows),
        "unanswerable": unanswerable,
        "unanswerable_with_results": with_results,
        "by_category": {c: _summary([r for r in rows if r["category"] == c]) for c in categories},
        "search_ms": {
            "p50": round(seconds[len(seconds) // 2] * 1000, 2),
            "p95": round(seconds[int(len(seconds) * 0.95)] * 1000, 2),
        },
        "queries": rows,
    }


def _summary(rows: list[dict]) -> dict:
    means = {name: round(fmean(row[name] for row in rows), 4) for name in METRICS} if rows else {}
    return {"queries": len(rows), **means}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATASET)
    parser.add_argument("--split", choices=SPLITS, default="validation")
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--query-style", choices=("category", "details"), default="category")
    parser.add_argument("--rows", type=Path, help="Ghi kết quả từng truy vấn ra file JSONL")
    args = parser.parse_args()
    contracts = load(args.data)
    splits = assign_splits(contracts)
    selected = [c for c in contracts if splits[c.title] == args.split]
    report = {"method": "bm25", "split": args.split}
    report |= evaluate(selected, args.k, args.query_style)
    rows = report.pop("queries")
    if args.rows:
        args.rows.parent.mkdir(parents=True, exist_ok=True)
        lines = (json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
        args.rows.write_text("".join(lines), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

"""Đọc ACORD: truy vấn, đoạn điều khoản và điểm liên quan 0–4 do chuyên gia chấm."""

import csv
import json
from pathlib import Path
from typing import NamedTuple

DATASET = Path("data/raw/datasets/acord")


class RankingData(NamedTuple):
    corpus: dict[str, str]
    queries: dict[str, str]
    qrels: dict[str, dict[str, int]]
    """query id → {clause id → điểm}. Clause không có trong qrels nghĩa là chưa được chấm."""


def load(split: str, root: Path = DATASET) -> RankingData:
    def read(path: Path) -> dict[str, str]:
        with path.open(encoding="utf-8") as handle:
            rows = (json.loads(line) for line in handle if line.strip())
            return {row["_id"]: row["text"] for row in rows}

    corpus = read(root / "documents" / "corpus.jsonl")
    queries = read(root / "annotations" / "queries.jsonl")
    qrels: dict[str, dict[str, int]] = {}
    # ID truy vấn có dấu ngoặc kép, nên phải đọc bằng csv thay vì tách theo tab.
    with (root / "annotations" / "qrels" / f"{split}.tsv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            qrels.setdefault(row["query-id"], {})[row["corpus-id"]] = int(row["score"])
    return RankingData(corpus, {query: queries[query] for query in qrels}, qrels)

"""Đánh giá truy xuất trên manifest JSONL tự chuẩn bị."""

import argparse
import hashlib
import json
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError

from clausia.evaluation.metrics import Span, is_relevant, reciprocal_rank, span_recall
from clausia.ingest.chunking import split_passages
from clausia.ingest.reader import MAX_BYTES, read_pages
from clausia.retrieval.bm25 import BM25Index


class Evidence(BaseModel):
    page_number: int | None = Field(ge=1)
    start: int = Field(ge=0)
    text: str = Field(min_length=1)


class Case(BaseModel):
    case_id: str = Field(min_length=1)
    document: str = Field(min_length=1)
    query: str = Field(min_length=1, max_length=200)
    evidence: list[Evidence]


def evaluate(manifest: Path, limit: int) -> dict:
    if not 1 <= limit <= 20:
        raise ValueError("k phải trong khoảng 1–20.")
    root = manifest.resolve().parent
    raw = manifest.read_bytes()
    cases = [Case.model_validate_json(line) for line in raw.splitlines() if line.strip()]
    if not cases or len({case.case_id for case in cases}) != len(cases):
        raise ValueError("Manifest cần ít nhất một case và case_id duy nhất.")

    checksums: dict[str, str] = {}
    loaded: dict[Path, tuple[dict[int | None, str], BM25Index]] = {}
    results = []
    recalls = []
    for case in cases:
        path = (root / case.document).resolve()
        if Path(case.document).is_absolute() or not path.is_relative_to(root):
            raise ValueError(f"{case.case_id}: đường dẫn phải nằm trong thư mục manifest.")
        if path not in loaded:
            with path.open("rb") as handle:
                content = handle.read(MAX_BYTES + 1)
            pages = read_pages(path.name, content)
            loaded[path] = {p.number: p.text for p in pages}, BM25Index(split_passages(pages))
            checksums[case.document] = hashlib.sha256(content).hexdigest()
        sources, index = loaded[path]
        for item in case.evidence:
            source = sources.get(item.page_number)
            if source is None or not source.startswith(item.text, item.start):
                raise ValueError(f"{case.case_id}: trích dẫn chưa khớp trang hoặc vị trí.")
        spans = [Span(e.page_number, e.start, e.start + len(e.text)) for e in case.evidence]
        hits = index.search(case.query, limit)
        relevance = [is_relevant(hit, spans) for hit in hits]
        if spans:
            recalls.append(span_recall(hits, spans))
        results.append(
            {
                "case_id": case.case_id,
                "answerable": bool(spans),
                "first_relevant_rank": relevance.index(True) + 1 if any(relevance) else None,
                "reciprocal_rank": reciprocal_rank(relevance),
                "returned": len(hits),
            }
        )
    answerable = [row for row in results if row["answerable"]]
    unanswerable = [row for row in results if not row["answerable"]]
    count = len(answerable)
    return {
        "method": "bm25",
        "k": limit,
        "manifest_sha256": hashlib.sha256(raw).hexdigest(),
        "document_sha256": checksums,
        "answerable": count,
        "hit_rate_at_k": (
            sum(row["first_relevant_rank"] is not None for row in answerable) / count
            if count
            else None
        ),
        "mrr_at_k": sum(r["reciprocal_rank"] for r in answerable) / count if count else None,
        "span_recall_at_k": sum(recalls) / count if count else None,
        "unanswerable": len(unanswerable),
        "unanswerable_with_results": sum(row["returned"] > 0 for row in unanswerable),
        "cases": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--k", type=int, default=5)
    args = parser.parse_args()
    try:
        report = evaluate(args.manifest, args.k)
    except (OSError, ValueError) as exc:
        message = "Manifest sai cấu trúc." if isinstance(exc, ValidationError) else str(exc)
        parser.exit(2, message + "\n")
    print(json.dumps(report, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()

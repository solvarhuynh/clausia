"""Evaluate passage retrieval on a prepared local validation manifest."""

import argparse
import hashlib
import json
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError

from docai.documents import MAX_BYTES, read_pages
from docai.retrieval import SourcePage, search_passages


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
    documents: dict[str, str] = {}
    results = []
    ranks = []
    negatives_with_hits = 0
    last_path = None
    pages: list[SourcePage] = []
    for case in cases:
        path = (root / case.document).resolve()
        if Path(case.document).is_absolute() or not path.is_relative_to(root):
            raise ValueError(f"{case.case_id}: đường dẫn phải nằm trong thư mục manifest.")
        if path != last_path:
            with path.open("rb") as handle:
                content = handle.read(MAX_BYTES + 1)
            pages = read_pages(path.name, content)
            documents[case.document] = hashlib.sha256(content).hexdigest()
            last_path = path
        sources = {p.number: p.text for p in pages}
        for span in case.evidence:
            source = sources.get(span.page_number)
            if source is None or not source.startswith(span.text, span.start):
                raise ValueError(f"{case.case_id}: trích dẫn chưa khớp trang hoặc vị trí.")
        hits = search_passages(pages, case.query, limit)
        rank = next((i for i, hit in enumerate(hits, 1) if any(
            hit.page_number == span.page_number and hit.start <= span.start
            and hit.end >= span.start + len(span.text) for span in case.evidence
        )), None)
        if case.evidence:
            ranks.append(rank)
        elif hits:
            negatives_with_hits += 1
        results.append({"case_id": case.case_id, "answerable": bool(case.evidence),
                        "first_relevant_rank": rank, "returned": len(hits)})
    return {
        "method": "bm25", "k": limit, "manifest_sha256": hashlib.sha256(raw).hexdigest(),
        "document_sha256": documents, "answerable": len(ranks),
        "hit_rate_at_k": sum(r is not None for r in ranks) / len(ranks) if ranks else None,
        "mrr_at_k": sum(1 / r for r in ranks if r) / len(ranks) if ranks else None,
        "unanswerable": len(cases) - len(ranks), "unanswerable_with_results": negatives_with_hits,
        "cases": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Đánh giá truy xuất trên manifest JSONL.")
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--k", type=int, default=5)
    args = parser.parse_args()
    try:
        report = evaluate(args.manifest, args.k)
    except (OSError, ValueError) as exc:
        parser.exit(2, ("Manifest sai cấu trúc." if isinstance(exc, ValidationError) else str(exc)) + "\n")
    print(json.dumps(report, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()

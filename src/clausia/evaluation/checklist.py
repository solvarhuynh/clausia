"""Đo danh sách rà soát trên CUAD: mẫu câu chữ có tìm ra điều khoản chuyên gia đã đánh dấu không."""

import argparse
import json
from pathlib import Path

from clausia.evaluation import cuad
from clausia.evaluation.metrics import Span
from clausia.review.checklist import RULES, Rule, find
from clausia.types import SourcePage


def score(rule: Rule, contracts: list[cuad.Contract]) -> dict:
    """Precision và recall tính theo hợp đồng.

    `located` là tỷ lệ hợp đồng có nhãn mà ít nhất một trong các đoạn hiển thị chạm vào đúng
    điều khoản. Nó chặt hơn recall: thấy mẫu ở sai chỗ thì không được tính.
    """
    true = false = missed = located = 0
    for contract in contracts:
        spans = next(q.spans for q in contract.queries if q.category == rule.cuad)
        found = find(rule, [SourcePage(contract.text, None)])
        true += bool(found and spans)
        false += bool(found and not spans)
        missed += bool(spans and not found)
        located += any(_touches(p.start, p.end, span) for p in found for span in spans)
    labelled = true + missed
    return {
        "labelled": labelled,
        "precision": round(true / (true + false), 3) if true + false else None,
        "recall": round(true / labelled, 3) if labelled else None,
        "located": round(located / labelled, 3) if labelled else None,
    }


def _touches(start: int, end: int, span: Span) -> bool:
    return start < span.end and span.start < end


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=cuad.DATASET)
    parser.add_argument("--split", choices=cuad.SPLITS, default="validation")
    args = parser.parse_args()
    contracts = cuad.load(args.data)
    splits = cuad.assign_splits(contracts)
    selected = [c for c in contracts if splits[c.title] == args.split]
    rules = {rule.id: score(rule, selected) for rule in RULES if rule.cuad}
    report = {"split": args.split, "contracts": len(selected), "rules": rules}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

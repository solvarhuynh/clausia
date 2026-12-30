"""Metric xếp hạng và khoảng tin cậy, tính trên kết quả từng truy vấn.

Ví dụ: `python -m clausia.evaluation.ranking runs/bm25.jsonl --baseline runs/old.jsonl`
"""

import argparse
import json
import math
import random
from collections import defaultdict
from pathlib import Path
from statistics import fmean

from clausia.evaluation.cuad import METRICS

MIN_QUERIES = 20
"""Ít mẫu hơn mức này thì một truy vấn đã làm Hit@5 đổi trên 5 điểm phần trăm."""


def average_precision(relevance: list[bool], total_relevant: int) -> float:
    """Chia cho mọi đoạn liên quan, nên đoạn không được trả về vẫn kéo điểm xuống."""
    if total_relevant <= 0:
        return 0.0
    hits = 0
    precision = 0.0
    for rank, relevant in enumerate(relevance, 1):
        if relevant:
            hits += 1
            precision += hits / rank
    return precision / total_relevant


def graded_ndcg(grades: list[int], all_grades: list[int], k: int) -> float:
    """nDCG@k với gain `2**grade - 1`. Thứ tự lý tưởng lấy từ mọi đoạn đã chấm."""

    def dcg(values: list[int]) -> float:
        return sum((2**grade - 1) / math.log2(rank + 1) for rank, grade in enumerate(values[:k], 1))

    ideal = dcg(sorted(all_grades, reverse=True))
    return dcg(grades) / ideal if ideal else 0.0


def bootstrap_ci(
    groups: dict[str, list[float]], samples: int = 1000, seed: int = 0
) -> tuple[float, float, float]:
    """Trả `(trung bình, cận 2,5%, cận 97,5%)`, lấy mẫu lại theo nhóm.

    Mỗi nhóm là một hợp đồng. Các truy vấn trong cùng hợp đồng phụ thuộc nhau, nên lấy mẫu lại
    từng truy vấn sẽ coi chúng là bằng chứng độc lập và cho khoảng quá hẹp.
    """
    totals = [(sum(values), len(values)) for values in groups.values() if values]
    if not totals:
        raise ValueError("Cần ít nhất một giá trị để tính khoảng tin cậy.")

    def mean(chosen: list[tuple[float, int]]) -> float:
        return sum(total for total, _ in chosen) / sum(count for _, count in chosen)

    rng = random.Random(seed)
    means = sorted(mean(rng.choices(totals, k=len(totals))) for _ in range(samples))
    low = means[int(samples * 0.025)]
    high = means[max(0, math.ceil(samples * 0.975) - 1)]
    return mean(totals), low, high


def by_contract(rows: list[dict], metric: str) -> dict[str, list[float]]:
    groups = defaultdict(list)
    for row in rows:
        groups[row["contract"]].append(row[metric])
    return dict(groups)


def difference(rows: list[dict], baseline: list[dict], metric: str) -> tuple[float, float, float]:
    """Khoảng tin cậy của hiệu trên từng truy vấn. Khoảng chứa 0 thì chưa kết luận được."""
    old = {(row["contract"], row["category"]): row[metric] for row in baseline}
    if old.keys() != {(row["contract"], row["category"]) for row in rows}:
        raise ValueError("Hai lần chạy phải có cùng các truy vấn.")
    paired = [
        {"contract": r["contract"], metric: r[metric] - old[r["contract"], r["category"]]}
        for r in rows
    ]
    return bootstrap_ci(by_contract(paired, metric))


def categories(rows: list[dict], metric: str = "hit_rate") -> list[tuple[str, int, float]]:
    """`(loại, số truy vấn, trung bình)`, tốt nhất đứng trước."""
    groups = defaultdict(list)
    for row in rows:
        groups[row["category"]].append(row[metric])
    table = [(name, len(values), fmean(values)) for name, values in groups.items()]
    return sorted(table, key=lambda item: (-item[2], item[0]))


def read_rows(path: Path) -> list[dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rows", type=Path, help="File từ `clausia.evaluation.cuad --rows`")
    parser.add_argument("--baseline", type=Path, help="Lần chạy cũ trên cùng các truy vấn")
    args = parser.parse_args()
    rows = read_rows(args.rows)
    baseline = read_rows(args.baseline) if args.baseline else None

    print(f"{len(rows)} truy vấn, {len(by_contract(rows, 'mrr'))} hợp đồng\n")
    print("| Metric | Trung bình | 95% |" + (" Chênh lệch | 95% |" if baseline else ""))
    print("| --- | ---: | ---: |" + (" ---: | ---: |" if baseline else ""))
    for metric in METRICS:
        mean, low, high = bootstrap_ci(by_contract(rows, metric))
        line = f"| {metric} | {mean:.3f} | {low:.3f}–{high:.3f} |"
        if baseline:
            mean, low, high = difference(rows, baseline, metric)
            line += f" {mean:+.3f} | {low:+.3f} – {high:+.3f} |"
        print(line)

    table = categories(rows)
    enough = [row for row in table if row[1] >= MIN_QUERIES]
    print(
        f"\n5 loại tốt nhất và 5 loại kém nhất, chỉ xét loại có ít nhất {MIN_QUERIES} truy vấn:\n"
    )
    print("| Loại | Truy vấn | Hit |\n| --- | ---: | ---: |")
    for name, count, mean in enough[:5] + enough[-5:]:
        print(f"| {name} | {count} | {mean:.2f} |")
    few = ", ".join(f"{name} ({count})" for name, count, _ in table if count < MIN_QUERIES)
    print(f"\nQuá ít mẫu để kết luận: {few or 'không có'}.")


if __name__ == "__main__":
    main()

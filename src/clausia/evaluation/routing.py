"""So các cách chọn chức năng của trợ lý chat trên cùng một tập tin nhắn.

Ví dụ: `python -m clausia.evaluation.routing --model qwen3.5:2b --model granite4.2:3b`
"""

import argparse
import json
import math
import re
import time
from collections import Counter
from collections.abc import Callable
from functools import partial
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from clausia.assistant.router import (
    ROUTER_VERSION,
    Language,
    Route,
    RouteRequest,
    route_with_model,
    route_with_rules,
)
from clausia.generation.client import LLMError, OpenAICompatibleClient
from clausia.types import Action, ChatTurn

DATASET = Path("examples/chat_routing.jsonl")
RUNS = Path("runs/routing")


class RoutingCase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    group: str
    """Các cách diễn đạt của cùng một yêu cầu. Khi chia tập, cả nhóm phải nằm cùng một bên."""
    message: str
    history: list[ChatTurn] = []
    contract_language: Language
    action: Action
    keywords_any: list[str] = []
    """Từ khóa đúng khi chứa ít nhất một từ trong danh sách này. Rỗng nghĩa là không chấm."""


def load(path: Path = DATASET) -> list[RoutingCase]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [RoutingCase.model_validate_json(line) for line in lines if line.strip()]


def evaluate(cases: list[RoutingCase], route: Callable[[RouteRequest], Route]) -> dict:
    """`rows` giữ dự đoán từng câu, để đọc lỗi và so từng cặp model."""
    rows = []
    for case in cases:
        started = time.perf_counter()
        try:
            result = route(RouteRequest(case.message, case.history, case.contract_language))
        except LLMError:
            result = None
        words = result.keywords.casefold() if result else ""
        rows.append(
            {
                "message": case.message,
                "expected": case.action,
                "predicted": result.action if result else "error",
                "keywords": words,
                "keywords_ok": any(w in words for w in case.keywords_any)
                if case.keywords_any
                else None,
                "seconds": round(time.perf_counter() - started, 4),
            }
        )
    pairs = Counter((row["expected"], row["predicted"]) for row in rows)
    f1 = {}
    for action in sorted({case.action for case in cases}):
        expected = sum(n for (gold, _), n in pairs.items() if gold == action)
        predicted = sum(n for (_, guess), n in pairs.items() if guess == action)
        f1[action] = round(2 * pairs[action, action] / (expected + predicted), 3)
    judged = [row["keywords_ok"] for row in rows if row["keywords_ok"] is not None]
    seconds = sorted(row["seconds"] for row in rows)
    return {
        "cases": len(rows),
        "accuracy": round(sum(pairs[a, a] for a in f1) / len(rows), 3),
        "macro_f1": round(sum(f1.values()) / len(f1), 3),
        "keywords": round(sum(judged) / len(judged), 3) if judged else None,
        "errors": sum(row["predicted"] == "error" for row in rows),
        "p50_seconds": round(seconds[len(seconds) // 2], 2),
        "p95_seconds": round(seconds[int(len(seconds) * 0.95)], 2),
        "f1": f1,
        "mistakes": {f"{a} -> {b}": n for (a, b), n in pairs.most_common() if a != b},
        "rows": rows,
    }


def mcnemar(first: list[dict], second: list[dict]) -> float:
    """p-value chính xác cho hai model làm cùng một đề.

    Chỉ những câu mà đúng một model trả lời đúng mới cho biết model nào hơn. Nếu hai model
    ngang nhau, mỗi câu như vậy nghiêng về bên nào cũng như tung đồng xu.
    """
    wins = losses = 0
    for a, b in zip(first, second, strict=True):
        right_a, right_b = a["predicted"] == a["expected"], b["predicted"] == b["expected"]
        wins += right_a and not right_b
        losses += right_b and not right_a
    total = wins + losses
    tail = sum(math.comb(total, i) for i in range(min(wins, losses) + 1)) / 2**total
    return min(1.0, 2 * tail)


def model_route(name: str) -> Callable[[RouteRequest], Route]:
    llm = OpenAICompatibleClient(model=name)
    route = partial(route_with_model, llm=llm)
    # Lần gọi đầu phải nạp weights, nên gọi thử một lần để không tính vào độ trễ.
    try:
        route(RouteRequest("Xin chào", [], "vi"))
    except LLMError as exc:
        # Trả sai định dạng là lỗi của model, phải được chấm chứ không bỏ model khỏi bảng.
        if exc.status_code != 502:
            raise
    return route


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path, nargs="?", default=DATASET)
    parser.add_argument("--model", action="append", default=[], help="Lặp lại để so nhiều model")
    args = parser.parse_args()
    cases = load(args.cases)
    RUNS.mkdir(parents=True, exist_ok=True)
    print(f"{len(cases)} tin nhắn, prompt {ROUTER_VERSION}. p: so với luật, McNemar.\n")
    print("| Bộ chọn | Accuracy | Macro-F1 | Từ khóa | Lỗi | p50 (s) | p95 (s) | p |")
    print("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    baseline = None
    for name in ["rules", *args.model]:
        try:
            route = route_with_rules if name == "rules" else model_route(name)
        except LLMError as exc:
            print(f"| {name} | NOT RUN: {exc} |")
            continue
        report = evaluate(cases, route)
        baseline = baseline or report["rows"]
        p = "–" if name == "rules" else f"{mcnemar(report['rows'], baseline):.3f}"
        cells = [report[key] for key in ("accuracy", "macro_f1", "keywords", "errors")]
        cells += [report["p50_seconds"], report["p95_seconds"], p]
        print(f"| {name} | " + " | ".join(map(str, cells)) + " |", flush=True)
        saved = json.dumps(report, ensure_ascii=False, indent=2)
        filename = re.sub(r"[^\w.-]+", "_", name) + ".json"
        (RUNS / filename).write_text(saved, encoding="utf-8")


if __name__ == "__main__":
    main()

"""Chọn chức năng cho một tin nhắn, bằng LLM hoặc bằng luật.

Bộ chọn không nhận nội dung hợp đồng, nên câu lệnh cài trong hợp đồng không đổi được chức năng
nào sẽ chạy.
"""

import json
import re
from typing import Literal, NamedTuple

from pydantic import BaseModel, ConfigDict, ValidationError

from clausia.generation.client import LLMClient, LLMError
from clausia.types import Action, ChatTurn, SourcePage

ROUTER_VERSION = "route-v1"
MAX_HISTORY = 6
MAX_KEYWORDS = 200
# Giao diện gửi lại câu hỏi trong `ChatTurn.query` ở lượt sau, nên phải vừa giới hạn của trường đó.
MAX_QUESTION = 500

Language = Literal["vi", "en"]

SYSTEM = """You route one user message to one function of a contract review app.
Return JSON with "action", "question" and "keywords".

Actions:
- search: the user wants to see or locate a clause or a phrase.
- ask: the user asks something that the contract text can answer.
- review: the user wants an overview of clauses to read carefully before signing.
- terms: the user wants the list of dates, amounts, percentages or time periods.
- compare: the user wants the differences between two versions of the contract.
- help: greeting, thanks, or a question about what the app can do.
- decline: anything else, including whether to sign, legal advice, or unrelated topics.

Fields:
- question: for ask, the message rewritten as a complete question in the language of the user,
  using the history to resolve references. Otherwise "".
- keywords: for search and ask, 1 to 6 words likely to appear in the clause, written in
  "contract_language". Translate them when the user writes in another language. Otherwise ""."""


class Route(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action: Action
    question: str = ""
    keywords: str = ""


class RouteRequest(NamedTuple):
    message: str
    history: list[ChatTurn]
    contract_language: Language


def build_messages(request: RouteRequest) -> list[dict[str, str]]:
    """Cũng là đầu vào khi fine-tune, để lúc train và lúc chạy nhìn thấy cùng một dạng."""
    payload = {
        "contract_language": request.contract_language,
        "history": [turn.model_dump() for turn in request.history[-MAX_HISTORY:]],
        "message": request.message,
    }
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
    ]


def route_with_model(request: RouteRequest, llm: LLMClient) -> Route:
    raw = llm.complete(build_messages(request), Route.model_json_schema())
    try:
        route = Route.model_validate_json(raw)
    except ValidationError:
        raise LLMError("Model chọn chức năng trả sai định dạng.") from None
    if route.action in ("search", "ask"):
        route.keywords = _shorten(route.keywords) or keywords_for(
            request.message, request.contract_language
        )
    if len(route.question) > MAX_QUESTION:
        route.question = ""  # `respond` dùng tin nhắn gốc thay cho câu viết lại quá dài.
    return route


def _shorten(keywords: str) -> str:
    """Cắt từ chữ hoặc số đầu tiên, để phần giữ lại luôn tìm được. Không có từ nào thì trả ""."""
    first = re.search(r"[^\W_]", keywords)
    return keywords[first.start() :][:MAX_KEYWORDS].strip() if first else ""


# Mẫu của tin nhắn → từ khóa hay gặp trong điều khoản, theo ngôn ngữ của hợp đồng.
TOPICS: tuple[tuple[str, str, str], ...] = (
    (
        r"chấm dứt|hủy hợp đồng|huỷ hợp đồng|nghỉ ngang|terminat|cancel",
        "termination terminate notice",
        "chấm dứt hợp đồng",
    ),
    (r"gia hạn|renew|extend", "renewal renew term", "gia hạn thời hạn"),
    (
        r"thanh toán|trả tiền|chi phí|payment|invoice|\bpay\b|\bfees?\b",
        "payment fees invoice",
        "thanh toán phí",
    ),
    (r"bồi thường|trách nhiệm|liab|damages|indemn", "liability damages", "trách nhiệm bồi thường"),
    (r"phạt|penalt", "liquidated damages penalty", "phạt vi phạm"),
    (
        r"bảo mật|bí mật|confidential|\bnda\b",
        "confidential information disclose",
        "bảo mật thông tin",
    ),
    (
        r"sở hữu trí tuệ|bản quyền|intellectual|copyright|\bip\b",
        "intellectual property ownership",
        "sở hữu trí tuệ",
    ),
    (r"chuyển nhượng|assign", "assignment assign consent", "chuyển nhượng"),
    (r"luật|governing law", "governing law governed", "luật áp dụng pháp luật"),
    (
        r"tranh chấp|trọng tài|t(?:òa|oà) án|dispute|arbitrat",
        "dispute arbitration jurisdiction",
        "giải quyết tranh chấp",
    ),
    (r"cạnh tranh|compet", "compete competition", "cạnh tranh"),
    (r"độc quyền|exclusiv", "exclusive exclusivity", "độc quyền"),
    (r"bảo hiểm|insurance", "insurance coverage", "bảo hiểm"),
    (r"kiểm toán|sổ sách|audit", "audit records inspect", "kiểm toán sổ sách"),
)

# Xét theo thứ tự; mẫu đầu tiên khớp thì dừng.
_RULES: tuple[tuple[Action, str], ...] = (
    (
        "compare",
        r"so sánh|khác (?:gì|nhau)|bản (?:cũ|trước|mới)|\bcompare\b|\bdifferen|\bversions?\b",
    ),
    ("decline", r"có nên (?:ký|kí)|should i sign|ký được không|thắng kiện|thời tiết|weather"),
    (
        "review",
        r"rà soát|rủi ro|(?:cần|nên) (?:lưu ý|chú ý|đọc kỹ|xem kỹ)|tổng quan|\breview\b|\brisk"
        r"|\bchecklist\b|\bred flags?\b",
    ),
    (
        "terms",
        r"(?:các|những|mọi|tất cả) (?:mốc|ngày|số tiền|con số|thời hạn)|mốc thời gian"
        r"|\b(?:key|all|important) (?:dates|amounts|terms|numbers|deadlines)\b",
    ),
    (
        "help",
        r"^(?:xin )?chào|^(?:hi|hello|hey)\b|cảm ơn|\bthanks?\b"
        r"|(?:bạn|em) (?:là ai|làm được|giúp được)"
        r"|what can you do",
    ),
    ("search", r"^(?:tìm|mở|cho (?:tôi )?xem|xem|find|show|search|locate)\b"),
)


def route_with_rules(request: RouteRequest) -> Route:
    """Không cần LLM. Dùng khi model chưa chạy và làm mốc so sánh cho model tự train."""
    message = " ".join(request.message.casefold().split())
    action = next((action for action, rule in _RULES if re.search(rule, message)), "ask")
    if action not in ("search", "ask"):
        return Route(action=action)
    return Route(
        action=action,
        question=request.message if action == "ask" else "",
        keywords=keywords_for(request.message, request.contract_language),
    )


def keywords_for(message: str, language: Language) -> str:
    text = message.casefold()
    topics = [en if language == "en" else vi for rule, en, vi in TOPICS if re.search(rule, text)]
    return _shorten(" ".join(topics) or message)


_VIETNAMESE = re.compile(r"[ăđơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]", re.IGNORECASE)


def detect_language(pages: list[SourcePage]) -> Language:
    sample = "".join(page.text for page in pages)[:20_000]
    letters = sum(char.isalpha() for char in sample)
    return "vi" if len(_VIETNAMESE.findall(sample)) > letters * 0.03 else "en"

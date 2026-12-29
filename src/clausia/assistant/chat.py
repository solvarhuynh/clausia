"""Chạy chức năng đã chọn và gói kết quả cho giao diện."""

import unicodedata

from clausia.assistant.router import (
    Route,
    RouteRequest,
    detect_language,
    route_with_model,
    route_with_rules,
)
from clausia.generation.answer import answer_question
from clausia.generation.client import LLMClient, LLMError
from clausia.retrieval.base import Retriever
from clausia.review.checklist import review
from clausia.review.compare import compare
from clausia.review.terms import key_terms
from clausia.types import ChatReply, ChatTurn, SourcePage

SEARCH_LIMIT = 5

HELP = (
    "Mình có thể tìm điều khoản, trả lời câu hỏi kèm trích dẫn, liệt kê các mục nên đọc kỹ, gom "
    "ngày tháng và số tiền, hoặc so sánh với phiên bản trước. Ví dụ: “Cần báo trước bao lâu để "
    "chấm dứt hợp đồng?”"
)
DECLINE = (
    "Mình chỉ hỗ trợ đọc hợp đồng này, không đưa ra tư vấn pháp lý hay quyết định thay bạn. Bạn có "
    "thể nhắn “rà soát hợp đồng” để xem các mục nên đọc kỹ trước khi quyết định."
)


def respond(
    message: str,
    history: list[ChatTurn],
    pages: list[SourcePage],
    retriever: Retriever,
    router_llm: LLMClient,
    llm: LLMClient,
    previous: list[SourcePage] | None = None,
) -> ChatReply:
    # Mẫu của luật viết ở dạng NFC; tin nhắn dán từ PDF hoặc macOS có thể ở dạng tách dấu.
    message = unicodedata.normalize("NFC", message)
    request = RouteRequest(message, history, detect_language(pages))
    try:
        route = route_with_model(request, router_llm)
        routed_by = "model"
    except LLMError:
        route = route_with_rules(request)
        routed_by = "rules"
    reply = _run(route, message, pages, retriever, llm, previous)
    return reply.model_copy(update={"routed_by": routed_by})


def _run(
    route: Route,
    message: str,
    pages: list[SourcePage],
    retriever: Retriever,
    llm: LLMClient,
    previous: list[SourcePage] | None,
) -> ChatReply:
    def reply(text: str, **fields) -> ChatReply:
        fields = {"action": route.action, **fields}
        return ChatReply(routed_by="rules", message=text, **fields)

    if route.action == "search":
        matches = retriever.search(route.keywords, SEARCH_LIMIT)
        text = f"Các đoạn liên quan nhất tới “{route.keywords}”." if matches else _nothing(route)
        return reply(text, query=route.keywords, matches=matches)

    if route.action == "ask":
        question = route.question.strip() or message
        try:
            answer = answer_question(question, retriever, llm, search=route.keywords)
        except LLMError as exc:
            matches = retriever.search(route.keywords, SEARCH_LIMIT)
            text = f"{exc} Trong lúc đó, đây là các đoạn liên quan để bạn tự đọc."
            return reply(
                text if matches else f"{exc} {_nothing(route)}",
                action="search",
                query=route.keywords,
                matches=matches,
            )
        text = {
            "answered": "AI viết câu trả lời này. Hãy đọc trích dẫn trước khi dựa vào.",
            "not_found": "Không thấy câu trả lời trong các đoạn đã đọc. Điều khoản vẫn có thể nằm "
            "ở chỗ khác.",
            "unverified": "AI có trả lời nhưng trích dẫn không khớp hợp đồng, nên mình giữ lại.",
        }[answer.status]
        return reply(text, query=question, answer=answer)

    if route.action == "review":
        items = review(pages)
        seen = sum(bool(item.matches) for item in items)
        return reply(
            f"Hợp đồng có câu chữ về {seen}/{len(items)} mục nên đọc kỹ. Mục không thấy có thể "
            "được viết bằng cách khác.",
            checklist=items,
        )

    if route.action == "terms":
        terms = key_terms(pages)
        return reply(
            f"Tìm thấy {len(terms)} ngày, số tiền, tỷ lệ và thời hạn."
            if terms
            else "Không nhận ra ngày, số tiền hay thời hạn nào.",
            terms=terms,
        )

    if route.action == "compare":
        if previous is None:
            return reply("Hãy đính kèm phiên bản trước của hợp đồng để so sánh.")
        changes = compare(previous, pages)
        return reply(
            f"Có {len(changes)} thay đổi so với phiên bản trước."
            if changes
            else "Hai phiên bản có cùng câu chữ ở những trang đọc được.",
            changes=changes,
        )

    return reply(HELP if route.action == "help" else DECLINE)


def _nothing(route: Route) -> str:
    return f"Không thấy đoạn nào chứa “{route.keywords}”."

"""Hỏi đáp có dẫn nguồn: truy xuất, sinh câu trả lời, rồi kiểm tra từng trích dẫn."""

import re

from pydantic import BaseModel, ConfigDict, ValidationError

from clausia.generation.client import LLMClient, LLMError
from clausia.generation.prompts import build_messages
from clausia.retrieval.base import Retriever
from clausia.types import Answer, Passage

MIN_QUOTE_WORDS = 2


class _Quote(BaseModel):
    model_config = ConfigDict(extra="forbid")

    passage: int
    quote: str


class _Draft(BaseModel):
    """Dạng JSON yêu cầu model trả về."""

    model_config = ConfigDict(extra="forbid")

    answerable: bool
    answer: str
    citations: list[_Quote]


def answer_question(
    question: str,
    retriever: Retriever,
    llm: LLMClient,
    limit: int = 5,
    search: str | None = None,
) -> Answer:
    """`search` là từ khóa dùng để tìm đoạn khi khác câu hỏi, ví dụ khác ngôn ngữ."""
    passages = retriever.search(search or question, limit)
    if not passages:
        return Answer(status="not_found")
    raw = llm.complete(build_messages(question, passages), _Draft.model_json_schema())
    try:
        draft = _Draft.model_validate_json(raw)
    except ValidationError:
        # `from None`: lỗi Pydantic chứa cả đầu vào, tức là nội dung hợp đồng.
        raise LLMError("LLM trả câu trả lời sai định dạng.") from None
    if not draft.answerable or not draft.answer.strip():
        return Answer(status="not_found")

    citations: list[Passage] = []
    rejected = 0
    for item in draft.citations:
        source = passages[item.passage - 1] if 1 <= item.passage <= len(passages) else None
        located = locate_quote(item.quote, source) if source else None
        if located is None:
            rejected += 1
        elif located not in citations:
            citations.append(located)
    if not citations:
        return Answer(status="unverified", rejected_citations=rejected)
    return Answer(
        status="answered",
        answer=draft.answer.strip(),
        citations=citations,
        rejected_citations=rejected,
    )


def locate_quote(quote: str, passage: Passage) -> Passage | None:
    """Tìm vị trí nguyên văn của `quote`; chỉ bỏ qua khác biệt về khoảng trắng.

    Trả về đúng câu chữ trong hợp đồng, không phải chuỗi do model viết.
    """
    words = quote.split()
    if len(words) < MIN_QUOTE_WORDS:
        return None
    found = re.search(r"\s+".join(map(re.escape, words)), passage.text)
    if found is None:
        return None
    return Passage(
        text=found.group(),
        page_number=passage.page_number,
        start=passage.start + found.start(),
        end=passage.start + found.end(),
    )

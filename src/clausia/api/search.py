"""Tìm, hỏi và chat trên một hợp đồng."""

from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import TypeAdapter, ValidationError

from clausia.api.deps import (
    Contract,
    get_llm,
    get_router_llm,
    load_previous,
    page_info,
    require_words,
    without_text,
)
from clausia.assistant.chat import respond
from clausia.generation.answer import answer_question
from clausia.generation.client import LLMClient, LLMError
from clausia.types import Answer, ChatReply, ChatTurn, SearchResult

router = APIRouter(prefix="/contracts", tags=["contracts"])

_TURNS = TypeAdapter(list[ChatTurn])


@router.post("/search")
def search_contract(
    contract: Contract,
    query: Annotated[str, Form(min_length=1, max_length=200)],
    limit: Annotated[int, Form(ge=1, le=20)] = 5,
) -> SearchResult:
    require_words(query)
    pages, index = contract
    return SearchResult(matches=index.search(query, limit), **page_info(pages))


@router.post("/ask")
def ask_contract(
    contract: Contract,
    question: Annotated[str, Form(min_length=1, max_length=500)],
    llm: Annotated[LLMClient, Depends(get_llm)],
) -> Answer:
    require_words(question)
    pages, index = contract
    try:
        result = answer_question(question, index, llm)
    except LLMError as exc:
        raise HTTPException(exc.status_code, str(exc)) from exc
    return result.model_copy(update=page_info(pages))


@router.post("/chat")
def chat(
    contract: Contract,
    message: Annotated[str, Form(min_length=1, max_length=500)],
    llm: Annotated[LLMClient, Depends(get_llm)],
    router_llm: Annotated[LLMClient, Depends(get_router_llm)],
    history: Annotated[str, Form(max_length=100_000, description="JSON: list[ChatTurn]")] = "[]",
    previous: Annotated[UploadFile | None, File(description="Phiên bản trước")] = None,
) -> ChatReply:
    """Chọn chức năng theo tin nhắn rồi chạy. Khi LLM tắt, việc chọn chuyển sang luật."""
    require_words(message)
    pages, index = contract
    try:
        turns = _TURNS.validate_json(history)
    except ValidationError as exc:
        raise HTTPException(422, "Lịch sử chat sai cấu trúc.") from exc
    old_pages = load_previous(previous) if previous else None
    result = respond(message, turns, pages, index, router_llm, llm, old_pages)
    info = page_info(pages) | {"previous_pages_without_text": without_text(old_pages or [])}
    return result.model_copy(update=info)

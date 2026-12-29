"""HTTP API: tìm, hỏi, rà soát, so sánh và chat trên hợp đồng người dùng gửi lên."""

from functools import lru_cache
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile
from pydantic import TypeAdapter, ValidationError

from clausia import config
from clausia.assistant.chat import respond
from clausia.generation.answer import answer_question
from clausia.generation.client import LLMClient, LLMError, OpenAICompatibleClient
from clausia.ingest.chunking import split_passages
from clausia.ingest.reader import MAX_BYTES, DocumentError, read_pages
from clausia.retrieval.bm25 import BM25Index
from clausia.review.checklist import review
from clausia.review.compare import compare
from clausia.review.terms import key_terms
from clausia.types import (
    Answer,
    ChatReply,
    ChatTurn,
    CompareResult,
    ReviewResult,
    SearchResult,
    SourcePage,
)

app = FastAPI(title=config.API_TITLE, version=config.API_VERSION)

_TURNS = TypeAdapter(list[ChatTurn])


@lru_cache(maxsize=4)
def _load(suffix: str, data: bytes) -> tuple[list[SourcePage], BM25Index]:
    """Đọc và lập chỉ mục một lần cho các câu hỏi liên tiếp trên cùng hợp đồng.

    Bốn hợp đồng gần nhất nằm trong bộ nhớ của tiến trình và mất khi tắt server.
    """
    pages = read_pages(f"contract{suffix}", data)
    return pages, BM25Index(split_passages(pages))


def load_contract(file: Annotated[UploadFile, File()]) -> tuple[list[SourcePage], BM25Index]:
    suffix = Path(file.filename or "").suffix.lower()
    try:
        return _load(suffix, file.file.read(MAX_BYTES + 1))
    except DocumentError as exc:
        raise HTTPException(exc.status_code, str(exc)) from exc


def get_llm() -> LLMClient:
    return OpenAICompatibleClient()


def get_router_llm() -> LLMClient:
    return OpenAICompatibleClient(model=config.ROUTER_MODEL)


Contract = Annotated[tuple[list[SourcePage], BM25Index], Depends(load_contract)]


def _page_info(pages: list[SourcePage]) -> dict:
    return {
        "pdf_pages": len(pages) if pages[0].number is not None else None,
        "pages_without_text": [
            p.number for p in pages if p.number is not None and not p.text.strip()
        ],
    }


@app.get("/health", tags=["system"])
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "clausia", "version": config.API_VERSION}


@app.post("/contracts/search", tags=["contracts"])
def search_contract(
    contract: Contract,
    query: Annotated[str, Form(min_length=1, max_length=200)],
    limit: Annotated[int, Form(ge=1, le=20)] = 5,
) -> SearchResult:
    pages, index = contract
    try:
        matches = index.search(query, limit)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return SearchResult(matches=matches, **_page_info(pages))


@app.post("/contracts/ask", tags=["contracts"])
def ask_contract(
    contract: Contract,
    question: Annotated[str, Form(min_length=1, max_length=500)],
    llm: Annotated[LLMClient, Depends(get_llm)],
) -> Answer:
    pages, index = contract
    try:
        result = answer_question(question, index, llm)
    except LLMError as exc:
        raise HTTPException(exc.status_code, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return result.model_copy(update=_page_info(pages))


@app.post("/contracts/review", tags=["contracts"])
def review_contract(contract: Contract) -> ReviewResult:
    """Các mục nên đọc kỹ, cùng ngày tháng và số tiền. Không gọi LLM."""
    pages, _ = contract
    return ReviewResult(checklist=review(pages), terms=key_terms(pages), **_page_info(pages))


@app.post("/contracts/compare", tags=["contracts"])
def compare_contracts(
    contract: Contract, previous: Annotated[UploadFile, File(description="Phiên bản trước")]
) -> CompareResult:
    """Khác biệt theo từng câu giữa phiên bản trước và `file`. Không gọi LLM."""
    return CompareResult(changes=compare(load_contract(previous)[0], contract[0]))


@app.post("/contracts/chat", tags=["contracts"])
def chat(
    contract: Contract,
    message: Annotated[str, Form(min_length=1, max_length=500)],
    llm: Annotated[LLMClient, Depends(get_llm)],
    router_llm: Annotated[LLMClient, Depends(get_router_llm)],
    history: Annotated[str, Form(max_length=100_000, description="JSON: list[ChatTurn]")] = "[]",
    previous: Annotated[UploadFile | None, File(description="Phiên bản trước")] = None,
) -> ChatReply:
    """Chọn chức năng theo tin nhắn rồi chạy. Khi LLM tắt, việc chọn chuyển sang luật."""
    pages, index = contract
    try:
        turns = _TURNS.validate_json(history)
    except ValidationError as exc:
        raise HTTPException(422, "Lịch sử chat sai cấu trúc.") from exc
    old_pages = load_contract(previous)[0] if previous else None
    try:
        result = respond(message, turns, pages, index, router_llm, llm, old_pages)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return result.model_copy(update=_page_info(pages))

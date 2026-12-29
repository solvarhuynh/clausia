"""HTTP API: tìm, hỏi, rà soát, so sánh và chat trên hợp đồng người dùng gửi lên."""

from functools import lru_cache
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import TypeAdapter, ValidationError

from clausia import config
from clausia.assistant.chat import respond
from clausia.generation.answer import answer_question
from clausia.generation.client import LLMClient, LLMError, OpenAICompatibleClient
from clausia.ingest.chunking import WORD, split_passages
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
    ErrorDetail,
    ReviewResult,
    SearchResult,
    SourcePage,
)

app = FastAPI(
    title=config.API_TITLE,
    version=config.API_VERSION,
    responses={422: {"model": ErrorDetail, "description": "Yêu cầu không hợp lệ"}},
)

_FIELDS = {
    "file": "Tệp hợp đồng",
    "previous": "Phiên bản trước",
    "query": "Từ khóa",
    "question": "Câu hỏi",
    "message": "Tin nhắn",
    "history": "Lịch sử chat",
    "limit": "Số kết quả",
}

_TURNS = TypeAdapter(list[ChatTurn])


@app.exception_handler(RequestValidationError)
async def invalid_request(_: Request, exc: RequestValidationError) -> JSONResponse:
    """Dạng mặc định của FastAPI lặp lại nguyên văn đầu vào, có thể là câu chữ của hợp đồng."""
    error = exc.errors()[0]
    field = _FIELDS.get(str(error["loc"][-1]), "Yêu cầu")
    if error["type"] == "missing":
        message = f"{field} đang trống."
    elif error["type"] == "string_too_long":
        message = f"{field} dài quá {error['ctx']['max_length']} ký tự."
    else:
        message = f"{field} không hợp lệ."
    return JSONResponse({"detail": message}, 422)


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


def _load_previous(file: UploadFile) -> list[SourcePage]:
    try:
        return load_contract(file)[0]
    except HTTPException as exc:
        raise HTTPException(exc.status_code, f"Phiên bản trước: {exc.detail}") from exc


def _require_words(text: str) -> None:
    # Kiểm tra ở đây thay vì bắt ValueError: lỗi Pydantic và lỗi mã hóa cũng là ValueError, và
    # thông báo của chúng có thể chứa nội dung hợp đồng.
    if not WORD.search(text):
        raise HTTPException(422, "Hãy nhập nội dung có chữ hoặc số.")


def get_llm() -> LLMClient:
    return OpenAICompatibleClient()


def get_router_llm() -> LLMClient:
    return OpenAICompatibleClient(model=config.ROUTER_MODEL)


Contract = Annotated[tuple[list[SourcePage], BM25Index], Depends(load_contract)]


def _page_info(pages: list[SourcePage]) -> dict:
    return {
        "pdf_pages": len(pages) if pages[0].number is not None else None,
        "pages_without_text": _without_text(pages),
    }


def _without_text(pages: list[SourcePage]) -> list[int]:
    return [p.number for p in pages if p.number is not None and not p.text.strip()]


@app.get("/health", tags=["system"])
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "clausia", "version": config.API_VERSION}


@app.post("/contracts/search", tags=["contracts"])
def search_contract(
    contract: Contract,
    query: Annotated[str, Form(min_length=1, max_length=200)],
    limit: Annotated[int, Form(ge=1, le=20)] = 5,
) -> SearchResult:
    _require_words(query)
    pages, index = contract
    return SearchResult(matches=index.search(query, limit), **_page_info(pages))


@app.post("/contracts/ask", tags=["contracts"])
def ask_contract(
    contract: Contract,
    question: Annotated[str, Form(min_length=1, max_length=500)],
    llm: Annotated[LLMClient, Depends(get_llm)],
) -> Answer:
    _require_words(question)
    pages, index = contract
    try:
        result = answer_question(question, index, llm)
    except LLMError as exc:
        raise HTTPException(exc.status_code, str(exc)) from exc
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
    pages, _ = contract
    old_pages = _load_previous(previous)
    return CompareResult(
        changes=compare(old_pages, pages),
        previous_pages_without_text=_without_text(old_pages),
        **_page_info(pages),
    )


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
    _require_words(message)
    pages, index = contract
    try:
        turns = _TURNS.validate_json(history)
    except ValidationError as exc:
        raise HTTPException(422, "Lịch sử chat sai cấu trúc.") from exc
    old_pages = _load_previous(previous) if previous else None
    result = respond(message, turns, pages, index, router_llm, llm, old_pages)
    info = _page_info(pages) | {"previous_pages_without_text": _without_text(old_pages or [])}
    return result.model_copy(update=info)

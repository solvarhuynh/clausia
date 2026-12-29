"""HTTP API: tìm và hỏi trên hợp đồng người dùng gửi lên."""

from functools import lru_cache
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile

from clausia import config
from clausia.generation.answer import answer_question
from clausia.generation.client import LLMClient, LLMError, OpenAICompatibleClient
from clausia.ingest.chunking import split_passages
from clausia.ingest.reader import MAX_BYTES, DocumentError, read_pages
from clausia.retrieval.bm25 import BM25Index
from clausia.types import Answer, SearchResult, SourcePage

app = FastAPI(title=config.API_TITLE, version=config.API_VERSION)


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

"""Phần các route dùng chung: đọc tệp tải lên, chọn LLM, thông tin trang."""

from functools import lru_cache
from pathlib import Path
from typing import Annotated

from fastapi import Depends, File, HTTPException, UploadFile

from clausia import config
from clausia.generation.client import LLMClient, OpenAICompatibleClient
from clausia.ingest.chunking import WORD, split_passages
from clausia.ingest.reader import MAX_BYTES, DocumentError, read_pages
from clausia.retrieval.bm25 import BM25Index
from clausia.types import SourcePage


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


def load_previous(file: UploadFile) -> list[SourcePage]:
    try:
        return load_contract(file)[0]
    except HTTPException as exc:
        raise HTTPException(exc.status_code, f"Phiên bản trước: {exc.detail}") from exc


def require_words(text: str) -> None:
    # Kiểm tra ở đây thay vì bắt ValueError: lỗi Pydantic và lỗi mã hóa cũng là ValueError, và
    # thông báo của chúng có thể chứa nội dung hợp đồng.
    if not WORD.search(text):
        raise HTTPException(422, "Hãy nhập nội dung có chữ hoặc số.")


def get_llm() -> LLMClient:
    return OpenAICompatibleClient()


def get_router_llm() -> LLMClient:
    return OpenAICompatibleClient(model=config.ROUTER_MODEL)


Contract = Annotated[tuple[list[SourcePage], BM25Index], Depends(load_contract)]


def page_info(pages: list[SourcePage]) -> dict:
    return {
        "pdf_pages": len(pages) if pages[0].number is not None else None,
        "pages_without_text": without_text(pages),
    }


def without_text(pages: list[SourcePage]) -> list[int]:
    return [p.number for p in pages if p.number is not None and not p.text.strip()]

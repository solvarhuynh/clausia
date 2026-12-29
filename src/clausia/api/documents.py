"""Rà soát và so sánh cả tài liệu. Không gọi LLM."""

from typing import Annotated

from fastapi import APIRouter, File, UploadFile

from clausia.api.deps import Contract, load_previous, page_info, without_text
from clausia.review.checklist import review
from clausia.review.compare import compare
from clausia.review.terms import key_terms
from clausia.types import CompareResult, ReviewResult

router = APIRouter(prefix="/contracts", tags=["contracts"])


@router.post("/review")
def review_contract(contract: Contract) -> ReviewResult:
    """Các mục nên đọc kỹ, cùng ngày tháng và số tiền. Không gọi LLM."""
    pages, _ = contract
    return ReviewResult(checklist=review(pages), terms=key_terms(pages), **page_info(pages))


@router.post("/compare")
def compare_contracts(
    contract: Contract, previous: Annotated[UploadFile, File(description="Phiên bản trước")]
) -> CompareResult:
    """Khác biệt theo từng câu giữa phiên bản trước và `file`. Không gọi LLM."""
    pages, _ = contract
    old_pages = load_previous(previous)
    return CompareResult(
        changes=compare(old_pages, pages),
        previous_pages_without_text=without_text(old_pages),
        **page_info(pages),
    )

"""Contract search API and legacy parse endpoints."""

from fastapi import FastAPI, File, Form, HTTPException, UploadFile, status

from docai.documents import MAX_BYTES, DocumentError, read_pages
from docai.retrieval import SearchResult, search_passages
from docai.shared.config import settings
from docai.shared.schema import DocumentType, UnifiedDocumentOutput

app = FastAPI(title=settings.api_title, version=settings.api_version)


@app.get("/health", tags=["system"])
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "docai", "version": settings.api_version}


@app.post("/contracts/search", response_model=SearchResult, tags=["contracts"])
def search_contract(
    file: UploadFile = File(...),
    query: str = Form(..., min_length=1, max_length=200),
    limit: int = Form(5, ge=1, le=20),
) -> SearchResult:
    try:
        pages = read_pages(file.filename or "", file.file.read(MAX_BYTES + 1))
        matches = search_passages(pages, query, limit)
    except DocumentError as exc:
        raise HTTPException(exc.status_code, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return SearchResult(
        matches=matches,
        pdf_pages=len(pages) if pages[0].number is not None else None,
        pages_without_text=[p.number for p in pages if p.number is not None and not p.text.strip()],
    )


@app.post("/parse/classic", response_model=UnifiedDocumentOutput, tags=["AI"])
async def parse_classic(
    file: UploadFile = File(...),
    document_type: DocumentType = Form(default=DocumentType.INVOICE),
) -> None:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Track A inference chưa được triển khai.",
    )


@app.post("/parse/vlm", response_model=UnifiedDocumentOutput, tags=["AI"])
async def parse_vlm(
    file: UploadFile = File(...),
    document_type: DocumentType = Form(default=DocumentType.INVOICE),
) -> None:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Track B inference chưa được triển khai.",
    )

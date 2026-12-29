"""HTTP API: tìm, hỏi, rà soát, so sánh và chat trên hợp đồng người dùng gửi lên."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from clausia import config
from clausia.api import documents, search
from clausia.api.deps import _load, get_llm, get_router_llm
from clausia.types import ErrorDetail

__all__ = ["_load", "app", "get_llm", "get_router_llm"]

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


@app.get("/health", tags=["system"])
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "clausia", "version": config.API_VERSION}


app.include_router(search.router)
app.include_router(documents.router)

"""Kiểu dữ liệu dùng chung giữa các bước. Module này không import module khác của clausia."""

from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, Field


@dataclass(frozen=True)
class SourcePage:
    """Văn bản một trang. `number` bắt đầu từ 1 với PDF và là None với TXT."""

    text: str
    number: int | None


class Passage(BaseModel):
    """Trích đoạn nguyên văn. `[start, end)` là offset ký tự Unicode trong trang nguồn."""

    text: str
    page_number: int | None
    start: int
    end: int


class SearchResult(BaseModel):
    matches: list[Passage]
    pdf_pages: int | None
    pages_without_text: list[int]


class Answer(BaseModel):
    """Kết quả hỏi đáp.

    `unverified` nghĩa là model có trả lời nhưng không trích dẫn nào khớp nguyên văn với
    nguồn, nên câu trả lời bị giữ lại. Trích dẫn khớp chứng minh câu chữ có trong hợp đồng,
    chưa chứng minh câu trả lời suy ra đúng từ câu chữ đó.
    """

    status: Literal["answered", "not_found", "unverified"]
    answer: str | None = None
    citations: list[Passage] = []
    rejected_citations: int = 0
    pdf_pages: int | None = None
    pages_without_text: list[int] = []


class CheckItem(BaseModel):
    """Một mục nên đọc kỹ. `matches` rỗng nghĩa là không thấy câu chữ khớp, chưa chắc là thiếu."""

    id: str
    label: str
    why: str
    matches: list[Passage]


class KeyTerm(BaseModel):
    kind: Literal["date", "money", "percent", "duration"]
    value: str
    source: Passage


class Change(BaseModel):
    """`before` nằm trong bản cũ, `after` nằm trong bản mới."""

    kind: Literal["added", "removed", "changed"]
    before: Passage | None = None
    after: Passage | None = None


class ReviewResult(BaseModel):
    checklist: list[CheckItem]
    terms: list[KeyTerm]
    pdf_pages: int | None
    pages_without_text: list[int]


class CompareResult(BaseModel):
    """Trang không có lớp chữ không được so, nên `changes` rỗng chưa chắc là hai bản giống nhau."""

    changes: list[Change]
    pdf_pages: int | None
    pages_without_text: list[int]
    previous_pages_without_text: list[int]


class ErrorDetail(BaseModel):
    """Mọi lỗi của API có cùng dạng này. `detail` không chứa nội dung hợp đồng."""

    detail: str


Action = Literal["search", "ask", "review", "terms", "compare", "help", "decline"]


class ChatTurn(BaseModel):
    """Một lượt trước đó, do giao diện gửi lại. Server không lưu hội thoại."""

    message: str = Field(max_length=500)
    action: Action
    query: str = Field(default="", max_length=500)


class ChatReply(BaseModel):
    """Kết quả một lượt chat.

    `routed_by` cho biết việc chọn chức năng do model hay do luật. `message` luôn là câu viết
    sẵn trong code; phần do LLM viết chỉ nằm trong `answer`, kèm trích dẫn đã đối chiếu.
    """

    action: Action
    routed_by: Literal["model", "rules"]
    message: str
    query: str = ""
    matches: list[Passage] = []
    answer: Answer | None = None
    checklist: list[CheckItem] = []
    terms: list[KeyTerm] = []
    changes: list[Change] = []
    pdf_pages: int | None = None
    pages_without_text: list[int] = []
    previous_pages_without_text: list[int] = []

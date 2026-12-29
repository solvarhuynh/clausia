"""Đọc hợp đồng PDF có lớp chữ hoặc TXT thành các trang văn bản."""

import logging
import unicodedata
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import DependencyError

from clausia.types import SourcePage

MAX_BYTES = 8 * 1024 * 1024
MAX_PAGES = 200
MAX_CHARACTERS = 1_000_000

# Cảnh báo của pypdf có thể chứa byte của tệp, mà nội dung hợp đồng không được vào log.
logging.getLogger("pypdf").setLevel(logging.CRITICAL)


class DocumentError(ValueError):
    def __init__(self, message: str, status_code: int = 422):
        super().__init__(message)
        self.status_code = status_code


def read_pages(filename: str, data: bytes) -> list[SourcePage]:
    """Trả văn bản ở dạng Unicode NFC.

    Một số PDF tách dấu tiếng Việt thành ký tự riêng ("ấ" thành ba ký tự). Không gộp lại thì
    "chấm dứt" gõ từ bàn phím không khớp với "chấm dứt" trong hợp đồng.
    """
    if len(data) > MAX_BYTES:
        raise DocumentError("Tệp vượt quá 8 MiB.", 413)
    suffix = Path(filename).suffix.lower()
    if suffix == ".txt":
        try:
            text = _clean(data.decode("utf-8-sig"))
        except UnicodeDecodeError as exc:
            raise DocumentError("Tệp TXT cần dùng mã hóa UTF-8.") from exc
        if "\x00" in text:
            raise DocumentError("Tệp TXT chứa dữ liệu nhị phân.")
        if len(text) > MAX_CHARACTERS:
            raise DocumentError("Văn bản vượt quá một triệu ký tự.", 413)
        pages = [SourcePage(text, None)]
    elif suffix == ".pdf":
        if b"%PDF-" not in data[:1024]:
            raise DocumentError("Tệp không có phần đầu PDF hợp lệ.")
        pages = _read_pdf(data)
    else:
        raise DocumentError("Hãy chọn tệp PDF hoặc TXT.", 415)
    if not any(page.text.strip() for page in pages):
        raise DocumentError("Không đọc được văn bản. Với PDF scan, hãy chạy OCR trước.")
    return pages


def _clean(text: str) -> str:
    """Đưa về NFC và thay nửa cặp surrogate lẻ, vì chuỗi chứa nó không ghi được ra UTF-8."""
    text = text.encode("utf-16", "surrogatepass").decode("utf-16", "replace")
    return unicodedata.normalize("NFC", text)


def _opens_without_password(reader: PdfReader) -> bool:
    """Nhiều PDF chỉ khóa quyền in hoặc sửa, trình đọc nào cũng mở được mà không hỏi mật khẩu."""
    try:
        return bool(reader.decrypt(""))
    except DependencyError:
        # PDF mã hóa AES cần thêm gói `cryptography`.
        return False


def _read_pdf(data: bytes) -> list[SourcePage]:
    try:
        reader = PdfReader(BytesIO(data))
        if reader.is_encrypted and not _opens_without_password(reader):
            raise DocumentError("Hãy mở khóa PDF trước khi tải lên.")
        if len(reader.pages) > MAX_PAGES:
            raise DocumentError("PDF vượt quá 200 trang.", 413)
        pages = []
        characters = 0
        for number, page in enumerate(reader.pages, 1):
            text = _clean(page.extract_text() or "")
            characters += len(text)
            if characters > MAX_CHARACTERS:
                raise DocumentError("Văn bản vượt quá một triệu ký tự.", 413)
            pages.append(SourcePage(text, number))
        return pages
    except DocumentError:
        raise
    except Exception as exc:
        # PDF hỏng làm pypdf ném gần như mọi loại lỗi, kể cả AttributeError và RecursionError.
        raise DocumentError("Không đọc được nội dung PDF.") from exc

"""Giao diện chung của mọi cách truy xuất, để API và bộ đánh giá thay được từng cách."""

from typing import Protocol

from clausia.types import Passage


class Retriever(Protocol):
    def search(self, query: str, limit: int) -> list[Passage]:
        """Trả tối đa `limit` đoạn, xếp từ liên quan nhất. Có thể trả danh sách rỗng."""
        ...

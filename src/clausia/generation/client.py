"""Gọi LLM qua API tương thích OpenAI: Ollama trên máy hoặc Vercel AI Gateway."""

from typing import Any, Protocol

import httpx

from clausia import config


class LLMError(RuntimeError):
    """LLM không trả được kết quả dùng được. Thông báo không chứa nội dung hợp đồng."""

    def __init__(self, message: str, status_code: int = 502) -> None:
        super().__init__(message)
        self.status_code = status_code


class LLMClient(Protocol):
    def complete(self, messages: list[dict[str, str]], schema: dict[str, Any]) -> str:
        """Trả chuỗi JSON theo `schema`."""
        ...


class OpenAICompatibleClient:
    def __init__(
        self, transport: httpx.BaseTransport | None = None, model: str | None = None
    ) -> None:
        self._transport = transport
        self._model = model or config.LLM_MODEL

    def complete(self, messages: list[dict[str, str]], schema: dict[str, Any]) -> str:
        body: dict[str, Any] = {
            "model": self._model,
            "messages": messages,
            "temperature": 0,
            "max_tokens": 1024,
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": "answer", "schema": schema, "strict": True},
            },
        }
        if config.LLM_REASONING:
            body["reasoning_effort"] = config.LLM_REASONING
        key = config.LLM_API_KEY
        try:
            with httpx.Client(
                timeout=config.LLM_TIMEOUT_SECONDS, transport=self._transport
            ) as http:
                response = http.post(
                    f"{config.LLM_BASE_URL.rstrip('/')}/chat/completions",
                    headers={"Authorization": f"Bearer {key}"} if key else {},
                    json=body,
                )
        except httpx.ConnectError as exc:
            raise LLMError("Chưa kết nối được với LLM. Hãy mở Ollama rồi thử lại.", 503) from exc
        except httpx.TimeoutException as exc:
            raise LLMError("LLM phản hồi quá lâu. Hãy thử câu hỏi ngắn hơn.", 504) from exc
        except (httpx.HTTPError, httpx.InvalidURL) as exc:
            raise LLMError("Mất kết nối với LLM.") from exc
        if response.status_code == 404:
            raise LLMError(f"LLM chưa có model {self._model}.", 503)
        if response.status_code != 200:
            raise LLMError(f"LLM trả lỗi HTTP {response.status_code}.")
        try:
            choice = response.json()["choices"][0]
            content = choice["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise LLMError("LLM trả phản hồi sai cấu trúc.") from exc
        if choice.get("finish_reason") == "length" or not isinstance(content, str):
            raise LLMError("LLM trả phản hồi chưa hoàn chỉnh.")
        return content

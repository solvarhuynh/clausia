"""Cấu hình của Clausia. Không đặt biến nào thì mọi thứ chạy trên máy."""

import os

API_TITLE = "Clausia"
API_VERSION = "0.2.0"

# Địa chỉ API tương thích OpenAI, gồm cả `/v1`. Mặc định là Ollama trên máy.
LLM_BASE_URL = os.getenv("CLAUSIA_LLM_BASE_URL", "http://127.0.0.1:11434/v1")
LLM_MODEL = os.getenv("CLAUSIA_LLM_MODEL", "qwen3.5:4b")
# Model chọn chức năng cho trợ lý chat. Model tự fine-tune ở lab 13 được cắm vào đây.
ROUTER_MODEL = os.getenv("CLAUSIA_ROUTER_MODEL", LLM_MODEL)
# Ollama không cần khóa; Vercel AI Gateway thì cần.
LLM_API_KEY = os.getenv("CLAUSIA_LLM_API_KEY", "")
# "none" tắt chế độ suy nghĩ của Qwen3, vốn rất chậm trên CPU. Để rỗng thì không gửi trường này.
LLM_REASONING = os.getenv("CLAUSIA_LLM_REASONING", "none")
# Dưới giới hạn 300 giây của Vercel Functions gói Hobby.
LLM_TIMEOUT_SECONDS = 280

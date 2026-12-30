import type { ChatReply, ChatTurn, CompareResult, ReviewResult, SearchResult } from "../types/contract";

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL ?? "/api";

async function post<T>(path: string, file: File, fields: Record<string, string | File>, signal: AbortSignal): Promise<T> {
  const form = new FormData();
  form.append("file", file);
  for (const [name, value] of Object.entries(fields)) form.append(name, value);
  const response = await fetch(`${apiBaseUrl}${path}`, { method: "POST", body: form, signal })
    .catch(error => {
      if (signal.aborted) throw error;
      throw new Error("Không kết nối được với Clausia. Hãy kiểm tra backend.");
    });
  if (!response.ok) {
    const error = await response.json().catch(() => null);
    if (typeof error?.detail === "string") throw new Error(error.detail);
    // Khi backend tắt, proxy của Vite trả 500 không có `detail`.
    throw new Error(response.status >= 500
      ? "Backend chưa chạy hoặc gặp lỗi. Hãy khởi động lại rồi thử lại."
      : "Không xử lý được yêu cầu.");
  }
  return response.json() as Promise<T>;
}

export const searchContract = (file: File, query: string, signal: AbortSignal) =>
  post<SearchResult>("/contracts/search", file, { query, limit: "20" }, signal);

export const reviewContract = (file: File, signal: AbortSignal) =>
  post<ReviewResult>("/contracts/review", file, {}, signal);

export const compareContracts = (file: File, previous: File, signal: AbortSignal) =>
  post<CompareResult>("/contracts/compare", file, { previous }, signal);

export const chatContract = (file: File, message: string, history: ChatTurn[], previous: File | null, signal: AbortSignal) =>
  post<ChatReply>("/contracts/chat", file,
    { message, history: JSON.stringify(history), ...(previous && { previous }) }, signal);

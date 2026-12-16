import type { ContractSearchResult, DocumentType, UnifiedDocumentOutput } from "../types/document";

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL ?? "/api";

export async function searchContract(file: File, query: string): Promise<ContractSearchResult> {
  const form = new FormData();
  form.append("file", file);
  form.append("query", query);
  const response = await fetch(`${apiBaseUrl}/contracts/search`, { method: "POST", body: form })
    .catch(() => { throw new Error("Không kết nối được với DocAI. Hãy kiểm tra backend."); });
  if (!response.ok) {
    const error = await response.json().catch(() => null);
    throw new Error(typeof error?.detail === "string" ? error.detail : "Không xử lý được yêu cầu tìm kiếm.");
  }
  return response.json() as Promise<ContractSearchResult>;
}

export async function healthCheck(): Promise<{ status: string }> {
  const response = await fetch(`${apiBaseUrl}/health`);
  if (!response.ok) throw new Error(`Health check failed: ${response.status}`);
  return response.json() as Promise<{ status: string }>;
}

export async function parseDocument(
  file: File,
  documentType: DocumentType,
  engine: "classic" | "vlm"
): Promise<UnifiedDocumentOutput> {
  const form = new FormData();
  form.append("file", file);
  form.append("document_type", documentType);

  const response = await fetch(`${apiBaseUrl}/parse/${engine}`, {
    method: "POST",
    body: form
  });
  if (!response.ok) throw new Error(`Document processing failed: ${response.status}`);
  return response.json() as Promise<UnifiedDocumentOutput>;
}

import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { searchContract } from "./services/api";
import type { ContractSearchResult } from "./types/document";

export default function App() {
  const [file, setFile] = useState<File | null>(null);
  const [query, setQuery] = useState("");
  const [result, setResult] = useState<ContractSearchResult | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [pdfUrl, setPdfUrl] = useState("");

  useEffect(() => {
    if (!file || !file.name.toLowerCase().endsWith(".pdf")) {
      setPdfUrl("");
      return;
    }
    const url = URL.createObjectURL(new Blob([file], { type: "application/pdf" }));
    setPdfUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  function clearResults() {
    setResult(null);
    setError("");
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!file || !query.trim() || busy) return;
    clearResults();
    if (file.size > 8 * 1024 * 1024) {
      setError("Vui lòng chọn tệp nhỏ hơn hoặc bằng 8 MiB.");
      return;
    }
    setBusy(true);
    try {
      setResult(await searchContract(file, query.trim()));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Hãy thử gửi lại tài liệu.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main>
      <header><span className="brand">DocAI</span></header>
      <h1>Tìm điều khoản trong hợp đồng</h1>
      <p className="intro">Tải hợp đồng lên và nhập cụm từ bạn muốn đối chiếu với bản gốc.</p>
      <form onSubmit={submit}>
        <fieldset disabled={busy}>
          <label htmlFor="contract">Hợp đồng</label>
          <input id="contract" type="file" accept=".pdf,.txt" required aria-describedby="formats"
            onChange={event => { setFile(event.target.files?.[0] ?? null); clearResults(); }} />
          <small id="formats">PDF có lớp chữ hoặc TXT UTF-8, tối đa 8 MiB.</small>
          <label htmlFor="query">Từ khóa điều khoản</label>
          <input id="query" type="search" value={query} required maxLength={200}
            placeholder="Ví dụ: governing law" onChange={event => { setQuery(event.target.value); clearResults(); }} />
          <button type="submit" disabled={!file || !query.trim()}>{busy ? "Đang tìm…" : "Tìm trong hợp đồng"}</button>
        </fieldset>
      </form>
      {error && <p role="alert" className="error">{error}</p>}
      <section aria-live="polite" aria-busy={busy}>
        {result && <>
          <h2>{result.matches.length ? "Đoạn cần đối chiếu" : "Chưa tìm thấy từ khóa"}</h2>
          {!result.matches.length && <p>Hãy thử thuật ngữ khác cùng ngôn ngữ với hợp đồng.</p>}
          {result.pages_without_text.length > 0 && <p>Trang cần OCR để tìm kiếm: {result.pages_without_text.join(", ")}.</p>}
          {result.matches.map(hit => (
            <article key={`${hit.page_number}-${hit.start}`}>
              <blockquote>{hit.text}</blockquote>
              {hit.page_number !== null && pdfUrl
                ? <a href={`${pdfUrl}#page=${hit.page_number}`} target="_blank" rel="noopener noreferrer">Mở trang {hit.page_number} của PDF</a>
                : <small>Ký tự {hit.start + 1}–{hit.end} của tệp TXT</small>}
            </article>
          ))}
        </>}
      </section>
    </main>
  );
}

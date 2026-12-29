import { useState } from "react";
import type { Entry, Passage, Saved } from "../../types/contract";
import { clauseOf, passagesOf, placeOf } from "../../utils/clauses";
import type { Language } from "../../utils/contract";
import { Strip } from "../../components/ClauseMap";
import { ArrowLeft, ArrowRight, Bookmark, Check, Copy } from "../../components/icons";

const FIRST_SHOWN = 5;
const MAX_OCR_PAGES = 12;

const CONTEXT = 60;

/** Mở đầu gần từ khớp đầu tiên và làm đậm các từ khớp, tách từ theo cùng cách với backend. */
function Quote({ text, query }: { text: string; query: string }) {
  const terms = new Set(query.toLowerCase().match(/[\p{L}\p{N}]+/gu));
  const parts = text.split(/([\p{L}\p{N}]+)/u);
  const matches = (index: number) => index % 2 === 1 && terms.has(parts[index].toLowerCase());
  let from = parts.findIndex((_, index) => matches(index));
  for (let length = 0; from > 0 && length < CONTEXT; from--) length += parts[from].length;
  from = Math.max(0, from);
  return <>{from > 0 && "… "}{parts.slice(from).map((part, index) => matches(from + index) ? <b key={index}>{part}</b> : part)}</>;
}

function CopyButton({ passage, fileName }: { passage: Passage; fileName: string }) {
  const [state, setState] = useState<"idle" | "done" | "failed">("idle");
  async function copy() {
    const text = `“${passage.text}”\n(${fileName}, ${placeOf(passage).toLowerCase()})`;
    const done = await navigator.clipboard.writeText(text).then(() => true, () => false);
    setState(done ? "done" : "failed");
    setTimeout(() => setState("idle"), 1600);
  }
  const label = { idle: "Chép trích dẫn", done: "Đã chép", failed: "Không chép được" }[state];
  return (
    <button type="button" className="icon-button" onClick={copy} aria-label={label} title={label} data-state={state}>
      {state === "done" ? <Check /> : <Copy />}
    </button>
  );
}

function emptyMessage(entry: Entry) {
  if (entry.mode === "search") {
    return { title: "Không thấy từ khóa này.", hint: "Thử từ khác cùng ngôn ngữ với hợp đồng." };
  }
  if (entry.data.status === "unverified") {
    return { title: "Câu trả lời bị giữ lại.", hint: "Trích dẫn của AI không khớp với hợp đồng. Hãy hỏi cụ thể hơn hoặc tìm bằng từ khóa." };
  }
  if (entry.data.status === "not_found") {
    return { title: "Chưa tìm thấy câu trả lời.", hint: "Điều khoản vẫn có thể nằm ở chỗ khác. Thử tìm bằng từ khóa." };
  }
  return null;
}

interface Props {
  entry: Entry;
  language: Language;
  fileName: string;
  active: Passage | null;
  saved: Saved[];
  positionOf: (passage: Passage) => number;
  onBack: () => void;
  onSelect: (passage: Passage) => void;
  onSave: (item: Saved) => void;
  onAsk: (question: string) => void;
  onPage: (page: number) => void;
}

export function Results({ entry, language, fileName, active, saved, positionOf, onBack, onSelect, onSave, onAsk, onPage }: Props) {
  const [expanded, setExpanded] = useState(false);
  const clause = clauseOf(entry);
  const title = clause?.label ?? entry.query;
  const passages = passagesOf(entry);
  const shown = expanded || (active && passages.indexOf(active) >= FIRST_SHOWN) ? passages : passages.slice(0, FIRST_SHOWN);
  const hidden = passages.length - shown.length;
  const empty = passages.length ? null : emptyMessage(entry);
  const unread = entry.data.pages_without_text;

  return (
    <div className="results">
      <div className="results-head">
        {/* Câu hỏi và từ khóa tự gõ đã nằm trong ô nhập, nên không lặp lại thành tiêu đề. */}
        {clause ? (
          <button type="button" className="icon-button" onClick={onBack} aria-label="Quay lại" title="Quay lại"><ArrowLeft /></button>
        ) : (
          <button type="button" className="back" onClick={onBack}><ArrowLeft />{entry.mode === "ask" ? "Câu hỏi khác" : "Mọi điều khoản"}</button>
        )}
        <h2 className={clause ? undefined : "visually-hidden"}>{title}</h2>
      </div>
      <p className="visually-hidden" role="status">
        {empty ? empty.title : entry.mode === "ask" ? "Đã có câu trả lời." : `Tìm thấy ${passages.length} đoạn.`}
      </p>
      {empty && <div className="empty"><p>{empty.title}</p><small>{empty.hint}</small></div>}
      {entry.mode === "ask" && entry.data.status === "answered" && (
        <div className="answer">
          <p>{entry.data.answer}</p>
          <small>
            AI viết. Đọc trích dẫn trước khi dựa vào.
            {entry.data.rejected_citations > 0 && ` Đã loại ${entry.data.rejected_citations} trích dẫn không khớp.`}
          </small>
        </div>
      )}
      {passages.length > 0 && <Strip marks={shown.map(positionOf)} active={active ? shown.indexOf(active) : -1} />}
      <ol className="passages">
        {shown.map(passage => {
          const kept = saved.some(item => item.passage === passage);
          return (
            <li key={`${passage.page_number}-${passage.start}-${passage.end}`} data-active={passage === active}>
              <button type="button" className="passage" aria-current={passage === active || undefined} onClick={() => onSelect(passage)}>
                <Quote text={passage.text} query={entry.mode === "search" ? entry.query : ""} />
              </button>
              <div className="passage-meta">
                <span>{placeOf(passage)}</span>
                <CopyButton passage={passage} fileName={fileName} />
                <button type="button" className="icon-button save" aria-pressed={kept} onClick={() => onSave({ title, passage })}
                  aria-label="Lưu vào phiếu" title={kept ? "Bỏ khỏi phiếu" : "Lưu vào phiếu"}><Bookmark /></button>
              </div>
            </li>
          );
        })}
      </ol>
      {hidden > 0 && <button type="button" className="link more" onClick={() => setExpanded(true)}>Thêm {hidden} đoạn</button>}
      {clause?.question && (
        <button type="button" className="follow" onClick={() => onAsk(clause.question![language])}>
          <small>Hỏi AI</small><span>{clause.question.vi}</span><ArrowRight />
        </button>
      )}
      {unread.length > 0 && (
        <p className="hint unread">
          Chưa đọc được vì cần OCR: trang{" "}
          {unread.slice(0, MAX_OCR_PAGES).map(page => (
            <button type="button" key={page} onClick={() => onPage(page)}>{page}</button>
          ))}
          {unread.length > MAX_OCR_PAGES && ` và ${unread.length - MAX_OCR_PAGES} trang khác`}
        </p>
      )}
    </div>
  );
}

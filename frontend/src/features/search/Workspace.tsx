import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { CSSProperties, MutableRefObject } from "react";
import { flushSync } from "react-dom";
import { DeskContext } from "../../components/desk";
import { Logo } from "../../components/Logo";
import type { Passage, Saved, Tab, Target } from "../../types/contract";
import { samePlace } from "../../utils/clauses";
import type { Language } from "../../utils/contract";
import { ChatPanel } from "../chat/ChatPanel";
import { useChat } from "../chat/useChat";
import { ComparePanel } from "../review/ComparePanel";
import { ReviewPanel } from "../review/ReviewPanel";
import { DocumentView } from "../viewer/DocumentView";
import { SearchPanel } from "./SearchPanel";
import { Slip } from "./Slip";

const TABS: [Tab, string][] = [["search", "Điều khoản"], ["review", "Rà soát"], ["compare", "So sánh"], ["chat", "Trợ lý"]];

/** Thông tin khung đọc báo về sau khi mở xong tệp. */
export interface Loaded {
  language: Language;
  pages: number | null;
  /** Số ký tự Unicode của tệp TXT, để đặt vạch trên bản đồ. */
  length: number;
}

interface Props {
  file: File;
  fileError: string;
  dragging: boolean;
  onPick: () => void;
  /** Trả về false để giữ lại hợp đồng đang mở. */
  canLeave: MutableRefObject<() => boolean>;
}

export function Workspace({ file, fileError, dragging, onPick, canLeave }: Props) {
  const [tab, setTab] = useState<Tab>("search");
  const [target, setTarget] = useState<Target | null>(null);
  const [trail, setTrail] = useState<Passage[]>([]);
  const [loaded, setLoaded] = useState<Loaded | null>(null);
  const [previous, setPrevious] = useState<File | null>(null);
  const [saved, setSaved] = useState<Saved[]>([]);
  const [slipOpen, setSlipOpen] = useState(false);
  const [pane, setPane] = useState<"panel" | "document">("panel");
  const chat = useChat(file, previous);
  const finder = useRef<HTMLTextAreaElement>(null);
  const composer = useRef<HTMLTextAreaElement>(null);
  const nextKey = useRef(0);
  const pageCount = loaded?.pages ?? null;
  const active = target?.passage ?? null;

  useEffect(() => {
    canLeave.current = () => !saved.length || window.confirm(`Đổi tệp sẽ xóa ${saved.length} đoạn đã lưu trong phiếu. Tiếp tục?`);
    return () => { canLeave.current = () => true; };
  }, [canLeave, saved.length]);

  // "/" đưa con trỏ vào ô nhập của tab đang mở; tab không có ô nhập thì mở tìm kiếm.
  useEffect(() => {
    const shortcut = (event: KeyboardEvent) => {
      const typing = event.target instanceof HTMLTextAreaElement || event.target instanceof HTMLInputElement && event.target.type !== "radio";
      if (event.key !== "/" || typing || event.ctrlKey || event.metaKey || event.altKey) return;
      event.preventDefault();
      // Phần tử đang ẩn không nhận được con trỏ, nên phải vẽ xong tab rồi mới gọi focus.
      flushSync(() => {
        setPane("panel");
        if (tab !== "chat") setTab("search");
      });
      (tab === "chat" ? composer : finder).current?.focus();
    };
    window.addEventListener("keydown", shortcut);
    return () => window.removeEventListener("keydown", shortcut);
  }, [tab]);

  const highlight = useCallback((passage: Passage | null, among: Passage[]) => {
    setTrail(among);
    setTarget(passage && { key: ++nextKey.current, page: passage.page_number, passage });
  }, []);

  const desk = useMemo(() => ({
    fileName: file.name,
    active,
    saved,
    positionOf: ({ page_number, start }: Passage) => page_number !== null && pageCount
      ? (page_number - 0.5) / pageCount
      : start / Math.max(loaded?.length ?? 0, start + 1),
    highlight,
    open: (passage: Passage, among: Passage[]) => { highlight(passage, among); setPane("document"); },
    openPage: (page: number) => { setTarget({ key: ++nextKey.current, page, passage: null }); setPane("document"); },
    toggleSaved: (item: Saved) => setSaved(list => list.some(other => samePlace(other.passage, item.passage))
      ? list.filter(other => !samePlace(other.passage, item.passage))
      : [...list, item])
  }), [file, active, saved, pageCount, loaded, highlight]);

  function ask(question: string) {
    setTab("chat");
    chat.send(question);
  }

  const position = active ? trail.indexOf(active) : -1;

  return (
    <DeskContext.Provider value={desk}>
      <main className="workspace" data-pane={pane} data-dragging={dragging}>
        <header className="topbar">
          <Logo />
          <div className="file">
            <h1 title={file.name} translate="no">{file.name}</h1>
            {pageCount !== null && <span>{pageCount} trang</span>}
            {fileError && <span className="file-error" role="alert">{fileError}</span>}
          </div>
          <div className="topbar-actions">
            {saved.length > 0 && (
              <button type="button" className="button button-soft" onClick={() => setSlipOpen(true)}>
                Phiếu <span className="count" key={saved.length}>{saved.length}</span>
              </button>
            )}
            <button type="button" className="button button-outline" onClick={onPick}>Đổi tệp</button>
          </div>
        </header>
        <section className="panel card" aria-label="Đọc hợp đồng">
          <fieldset className="modes" style={{ "--at": TABS.findIndex(([value]) => value === tab) } as CSSProperties}>
            <legend className="visually-hidden">Chức năng</legend>
            {TABS.map(([value, label]) => (
              <label key={value}>
                <input type="radio" name="tab" value={value} checked={tab === value} onChange={() => setTab(value)} />
                <span>{label}</span>
              </label>
            ))}
          </fieldset>
          {/* Tab ẩn vẫn được giữ lại, nên đổi tab không mất kết quả hay làm dừng việc đang chạy. */}
          <div className="tab" hidden={tab !== "search"}>
            <SearchPanel file={file} loaded={loaded} input={finder} onAsk={ask} />
          </div>
          <div className="tab" hidden={tab !== "review"}>
            <div className="panel-body"><ReviewPanel file={file} shown={tab === "review"} /></div>
          </div>
          <div className="tab" hidden={tab !== "compare"}>
            <div className="panel-body"><ComparePanel file={file} previous={previous} shown={tab === "compare"} onPrevious={setPrevious} /></div>
          </div>
          <div className="tab" hidden={tab !== "chat"}>
            <ChatPanel chat={chat} input={composer} previous={previous} shown={tab === "chat"} onPrevious={setPrevious} />
          </div>
        </section>
        <DocumentView file={file} target={target} position={position} total={trail.length}
          onStep={step => { const next = trail[position + step]; if (next) highlight(next, trail); }}
          onLoaded={setLoaded} />
        <div className="pane-switch" role="group" aria-label="Chuyển màn hình">
          <button type="button" aria-pressed={pane === "panel"} onClick={() => setPane("panel")}>Tra cứu</button>
          <button type="button" aria-pressed={pane === "document"} onClick={() => setPane("document")}>Hợp đồng</button>
        </div>
        <div className="drop-veil" aria-hidden="true"><span>Thả để đổi hợp đồng</span></div>
        {slipOpen && <Slip fileName={file.name} items={saved} onRemove={desk.toggleSaved} onClose={() => setSlipOpen(false)} />}
      </main>
    </DeskContext.Provider>
  );
}

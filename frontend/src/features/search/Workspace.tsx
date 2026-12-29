import { useCallback, useEffect, useRef, useState } from "react";
import type { MutableRefObject } from "react";
import { askContract, searchContract } from "../../services/api";
import type { Entry, Mode, Passage, Saved, Target } from "../../types/contract";
import { CLAUSES, clauseOf, passagesOf } from "../../utils/clauses";
import type { Language } from "../../utils/contract";
import { Ask, History } from "./Ask";
import { ClauseMap } from "../../components/ClauseMap";
import type { ClauseRow } from "../../components/ClauseMap";
import { DocumentView } from "../viewer/DocumentView";
import { Finder } from "./Finder";
import { Logo } from "../../components/Logo";
import { Results } from "./Results";
import { Slip } from "./Slip";
import { Waiting } from "./Waiting";

const MAX_MARKS = 5;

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

const messageOf = (failure: unknown) => (failure instanceof Error ? failure.message : "Hãy thử gửi lại.");

export function Workspace({ file, fileError, dragging, onPick, canLeave }: Props) {
  const [mode, setMode] = useState<Mode>("search");
  const [text, setText] = useState("");
  const [entries, setEntries] = useState<Entry[]>([]);
  const [current, setCurrent] = useState<Entry | null>(null);
  const [pending, setPending] = useState<Mode | null>(null);
  const [error, setError] = useState<{ message: string; retry: () => void } | null>(null);
  const [target, setTarget] = useState<Target | null>(null);
  const [loaded, setLoaded] = useState<Loaded | null>(null);
  const [scan, setScan] = useState(0);
  const [saved, setSaved] = useState<Saved[]>([]);
  const [slipOpen, setSlipOpen] = useState(false);
  const [pane, setPane] = useState<"panel" | "document">("panel");
  const request = useRef<AbortController | null>(null);
  const input = useRef<HTMLTextAreaElement>(null);
  const known = useRef<Entry[]>([]);
  const nextKey = useRef(0);
  const language = loaded?.language ?? "en";
  const pageCount = loaded?.pages ?? null;

  const remember = useCallback((entry: Entry) => {
    known.current = [entry, ...known.current];
    setEntries(known.current);
  }, []);
  const recall = (kind: Mode, query: string) =>
    known.current.find(entry => entry.mode === kind && entry.query === query);

  useEffect(() => {
    canLeave.current = () => !saved.length || window.confirm(`Đổi tệp sẽ xóa ${saved.length} đoạn đã lưu trong phiếu. Tiếp tục?`);
    return () => { canLeave.current = () => true; };
  }, [canLeave, saved.length]);

  useEffect(() => {
    const shortcut = (event: KeyboardEvent) => {
      const typing = event.target instanceof HTMLTextAreaElement || event.target instanceof HTMLInputElement;
      if (event.key !== "/" || typing || event.ctrlKey || event.metaKey || event.altKey) return;
      event.preventDefault();
      setPane("panel");
      input.current?.focus();
    };
    window.addEventListener("keydown", shortcut);
    return () => {
      window.removeEventListener("keydown", shortcut);
      request.current?.abort();
    };
  }, []);

  // Tìm lần lượt từng điều khoản để dựng bản đồ. Backend chỉ đọc hợp đồng ở lần đầu.
  useEffect(() => {
    if (!loaded) return;
    const controller = new AbortController();
    async function build(from: Language) {
      for (const clause of CLAUSES) {
        const query = clause.query[from];
        if (recall("search", query)) continue;
        const data = await searchContract(file, query, controller.signal);
        if (controller.signal.aborted) return;
        remember({ id: ++nextKey.current, mode: "search", query, data });
      }
    }
    build(loaded.language).catch(failure => {
      if (!controller.signal.aborted) {
        setError({ message: messageOf(failure), retry: () => { setError(null); setScan(count => count + 1); } });
      }
    });
    return () => controller.abort();
  }, [file, loaded, scan, remember]);

  const goTo = useCallback((page: number | null, passage: Passage | null) => {
    setTarget({ key: ++nextKey.current, page, passage });
  }, []);

  function show(entry: Entry) {
    setMode(entry.mode);
    setText(clauseOf(entry) ? "" : entry.query);
    setCurrent(entry);
    setError(null);
    const first = passagesOf(entry)[0];
    if (first) goTo(first.page_number, first);
    else setTarget(null);
  }

  function back(nextMode = mode) {
    cancel();
    setMode(nextMode);
    setCurrent(null);
    setTarget(null);
    setText("");
  }

  function cancel() {
    request.current?.abort();
    request.current = null;
    setPending(null);
  }

  async function run(kind: Mode, raw: string) {
    const query = raw.trim();
    if (!query) {
      input.current?.focus();
      return;
    }
    cancel();
    setMode(kind);
    setText(query);
    setError(null);
    const earlier = recall(kind, query);
    if (earlier) {
      show(earlier);
      return;
    }
    const controller = new AbortController();
    request.current = controller;
    setPending(kind);
    try {
      const id = ++nextKey.current;
      const entry: Entry = kind === "search"
        ? { id, query, mode: kind, data: await searchContract(file, query, controller.signal) }
        : { id, query, mode: kind, data: await askContract(file, query, controller.signal) };
      if (controller.signal.aborted) return;
      remember(entry);
      show(entry);
    } catch (failure) {
      if (controller.signal.aborted) return;
      setCurrent(null);
      setError({ message: messageOf(failure), retry: () => run(kind, query) });
    }
    if (request.current === controller) setPending(null);
  }

  const toggleSaved = (item: Saved) => setSaved(list =>
    list.some(other => other.passage === item.passage) ? list.filter(other => other.passage !== item.passage) : [...list, item]);

  /** Vị trí của đoạn trong hợp đồng, từ 0 tới 1. */
  const positionOf = ({ page_number, start }: Passage) => page_number !== null && pageCount
    ? (page_number - 0.5) / pageCount
    : start / Math.max(loaded?.length ?? 0, start + 1);

  const rows = CLAUSES.map((clause): ClauseRow => {
    const entry = entries.find(item => item.mode === "search" && item.query === clause.query[language]);
    if (!entry) return { label: clause.label, state: "waiting", marks: [], place: pageCount === null ? undefined : "" };
    const passages = passagesOf(entry);
    return {
      label: clause.label,
      state: passages.length ? "found" : "empty",
      marks: passages.slice(0, MAX_MARKS).map(positionOf),
      place: pageCount !== null && passages[0]?.page_number ? `Trang ${passages[0].page_number}` : undefined
    };
  });

  const passages = current ? passagesOf(current) : [];
  const activeIndex = target?.passage ? passages.indexOf(target.passage) : -1;

  let body;
  if (pending) body = <Waiting mode={pending} />;
  else if (current) {
    body = <Results key={current.id} entry={current} language={language} fileName={file.name} active={target?.passage ?? null}
      saved={saved} positionOf={positionOf} onBack={() => back()} onSave={toggleSaved} onAsk={question => run("ask", question)}
      onSelect={passage => { goTo(passage.page_number, passage); setPane("document"); }}
      onPage={page => { goTo(page, null); setPane("document"); }} />;
  } else if (mode === "ask") {
    body = <Ask language={language} asked={entries.filter(entry => entry.mode === "ask")} onAsk={question => run("ask", question)} />;
  } else {
    body = (
      <>
        <ClauseMap rows={rows} onSelect={label => run("search", CLAUSES.find(clause => clause.label === label)!.query[language])} />
        <History entries={entries.filter(entry => entry.mode === "search" && !clauseOf(entry))} onShow={show} />
      </>
    );
  }

  return (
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
      <section className="panel card" aria-label="Tra cứu">
        <Finder ref={input} mode={mode} text={text} busy={pending !== null} onMode={back} onText={setText}
          onSubmit={() => run(mode, text)} onCancel={cancel} />
        <div className="panel-body" key={pending ?? current?.id ?? mode}>
          {error && !pending && (
            <div className="error" role="alert">
              <p>{error.message}</p>
              <button type="button" className="link" onClick={error.retry}>Thử lại</button>
            </div>
          )}
          {body}
        </div>
      </section>
      <DocumentView file={file} target={target} position={activeIndex} total={passages.length}
        onStep={step => { const next = passages[activeIndex + step]; if (next) goTo(next.page_number, next); }}
        onLoaded={setLoaded} />
      <div className="pane-switch" role="group" aria-label="Chuyển màn hình">
        <button type="button" aria-pressed={pane === "panel"} onClick={() => setPane("panel")}>Tra cứu</button>
        <button type="button" aria-pressed={pane === "document"} onClick={() => setPane("document")}>Hợp đồng</button>
      </div>
      <div className="drop-veil" aria-hidden="true"><span>Thả để đổi hợp đồng</span></div>
      {slipOpen && <Slip fileName={file.name} items={saved} onRemove={toggleSaved} onClose={() => setSlipOpen(false)} />}
    </main>
  );
}

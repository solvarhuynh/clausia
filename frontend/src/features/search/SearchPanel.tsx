import { useCallback, useEffect, useRef, useState } from "react";
import type { RefObject } from "react";
import { ClauseMap } from "../../components/ClauseMap";
import type { ClauseRow } from "../../components/ClauseMap";
import { useDesk } from "../../components/desk";
import { Failure } from "../../components/Failure";
import { Field } from "../../components/Field";
import { Waiting } from "../../components/Waiting";
import { searchContract } from "../../services/api";
import type { Entry } from "../../types/contract";
import { CLAUSES, clauseOf } from "../../utils/clauses";
import type { Language } from "../../utils/contract";
import { messageOf } from "../../utils/useRequest";
import { Results } from "./Results";
import type { Loaded } from "./Workspace";

const MAX_MARKS = 5;

interface Props {
  file: File;
  loaded: Loaded | null;
  input: RefObject<HTMLTextAreaElement>;
  onAsk: (question: string) => void;
}

/** Bản đồ điều khoản và tìm theo từ khóa. */
export function SearchPanel({ file, loaded, input, onAsk }: Props) {
  const { positionOf, highlight } = useDesk();
  const [text, setText] = useState("");
  const [entries, setEntries] = useState<Entry[]>([]);
  const [current, setCurrent] = useState<Entry | null>(null);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<{ message: string; retry: () => void } | null>(null);
  const [scan, setScan] = useState(0);
  const request = useRef<AbortController | null>(null);
  const known = useRef<Entry[]>([]);
  const nextId = useRef(0);
  const language = loaded?.language ?? "en";
  const paged = loaded !== null && loaded.pages !== null;

  const remember = useCallback((entry: Entry) => {
    known.current = [entry, ...known.current];
    setEntries(known.current);
  }, []);
  const recall = (query: string) => known.current.find(entry => entry.query === query);

  useEffect(() => () => request.current?.abort(), []);

  // Tìm lần lượt từng điều khoản để dựng bản đồ. Backend chỉ đọc hợp đồng ở lần đầu.
  useEffect(() => {
    if (!loaded) return;
    const controller = new AbortController();
    async function build(from: Language) {
      for (const clause of CLAUSES) {
        const query = clause.query[from];
        if (recall(query)) continue;
        const data = await searchContract(file, query, controller.signal);
        if (controller.signal.aborted) return;
        remember({ id: ++nextId.current, query, data });
      }
    }
    build(loaded.language).catch(failure => {
      if (!controller.signal.aborted) {
        setError({ message: messageOf(failure), retry: () => { setError(null); setScan(count => count + 1); } });
      }
    });
    return () => controller.abort();
  }, [file, loaded, scan, remember]);

  function show(entry: Entry) {
    setText(clauseOf(entry) ? "" : entry.query);
    setCurrent(entry);
    setError(null);
    highlight(entry.data.matches[0] ?? null, entry.data.matches);
  }

  function back() {
    cancel();
    setCurrent(null);
    setText("");
    highlight(null, []);
  }

  function cancel() {
    request.current?.abort();
    request.current = null;
    setPending(false);
  }

  async function run(raw: string) {
    const query = raw.trim();
    if (!query) {
      input.current?.focus();
      return;
    }
    cancel();
    setText(query);
    setError(null);
    const earlier = recall(query);
    if (earlier) {
      show(earlier);
      return;
    }
    const controller = new AbortController();
    request.current = controller;
    setPending(true);
    try {
      const entry = { id: ++nextId.current, query, data: await searchContract(file, query, controller.signal) };
      if (controller.signal.aborted) return;
      remember(entry);
      show(entry);
    } catch (failure) {
      if (controller.signal.aborted) return;
      setCurrent(null);
      setError({ message: messageOf(failure), retry: () => run(query) });
    }
    if (request.current === controller) setPending(false);
  }

  const rows = CLAUSES.map((clause): ClauseRow => {
    const entry = entries.find(item => item.query === clause.query[language]);
    if (!entry) return { label: clause.label, state: "waiting", marks: [], place: paged ? "" : undefined };
    const { matches } = entry.data;
    return {
      label: clause.label,
      state: matches.length ? "found" : "empty",
      marks: matches.slice(0, MAX_MARKS).map(positionOf),
      place: paged && matches[0]?.page_number ? `Trang ${matches[0].page_number}` : undefined
    };
  });
  const typed = entries.filter(entry => !clauseOf(entry));

  let body;
  if (pending) body = <Waiting label="Đang tìm…" />;
  else if (current) body = <Results key={current.id} entry={current} onBack={back} onAsk={onAsk} />;
  else {
    body = (
      <>
        <ClauseMap rows={rows} onSelect={label => run(CLAUSES.find(clause => clause.label === label)!.query[language])} />
        {typed.length > 0 && (
          <nav className="history" aria-label="Đã tra">
            {typed.map(entry => <button type="button" key={entry.id} onClick={() => show(entry)}>{entry.query}</button>)}
          </nav>
        )}
      </>
    );
  }

  return (
    <>
      <div className="finder">
        <Field ref={input} search label="Từ khóa" placeholder="Tìm từ khóa khác…" action="Tìm" maxLength={200} text={text} busy={pending}
          onText={setText} onSubmit={() => run(text)} onCancel={cancel} />
      </div>
      <div className="panel-body" key={pending ? "pending" : current?.id ?? "map"}>
        {error && !pending && <Failure message={error.message} onRetry={error.retry} />}
        {body}
      </div>
    </>
  );
}

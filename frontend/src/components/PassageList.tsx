import { useState } from "react";
import type { Passage } from "../types/contract";
import { placeOf, samePlace } from "../utils/clauses";
import { Strip } from "./ClauseMap";
import { useDesk } from "./desk";
import { Bookmark, Check, Copy } from "./icons";

const FIRST_SHOWN = 5;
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

function CopyButton({ passage }: { passage: Passage }) {
  const { fileName } = useDesk();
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

interface Props {
  passages: Passage[];
  /** Tên mục ghi trong phiếu khi người dùng lưu đoạn. */
  title: string;
  query?: string;
  firstShown?: number;
  /** Vẽ dải vị trí của các đoạn đang hiện. */
  strip?: boolean;
}

export function PassageList({ passages, title, query = "", firstShown = FIRST_SHOWN, strip = false }: Props) {
  const { active, saved, positionOf, open, toggleSaved } = useDesk();
  const [expanded, setExpanded] = useState(false);
  const shown = expanded || (active && passages.indexOf(active) >= firstShown) ? passages : passages.slice(0, firstShown);
  const hidden = passages.length - shown.length;
  return (
    <>
      {strip && shown.length > 0 && <Strip marks={shown.map(positionOf)} active={active ? shown.indexOf(active) : -1} />}
      <ol className="passages">
        {shown.map(passage => {
          const kept = saved.some(item => samePlace(item.passage, passage));
          return (
            <li key={`${passage.page_number}-${passage.start}-${passage.end}`} data-active={passage === active}>
              <button type="button" className="passage" aria-current={passage === active || undefined} onClick={() => open(passage, passages)}>
                <Quote text={passage.text} query={query} />
              </button>
              <div className="passage-meta">
                <span>{placeOf(passage)}</span>
                <CopyButton passage={passage} />
                <button type="button" className="icon-button save" aria-pressed={kept} onClick={() => toggleSaved({ title, passage })}
                  aria-label="Lưu vào phiếu" title={kept ? "Bỏ khỏi phiếu" : "Lưu vào phiếu"}><Bookmark /></button>
              </div>
            </li>
          );
        })}
      </ol>
      {hidden > 0 && <button type="button" className="link more" onClick={() => setExpanded(true)}>Thêm {hidden} đoạn</button>}
    </>
  );
}

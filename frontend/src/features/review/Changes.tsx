import { useState } from "react";
import type { Change, Passage } from "../../types/contract";
import { useDesk } from "../../components/desk";
import { placeOf } from "../../utils/clauses";
import { diffWords } from "../../utils/diff";

const LABELS = { changed: "Sửa", added: "Thêm", removed: "Bỏ" } as const;
const FIRST_SHOWN = 30;

/** Từ bị bỏ gạch ngang, từ mới tô xanh. Câu đã bỏ không còn trong bản đang mở nên không bấm được. */
export function Changes({ changes }: { changes: Change[] }) {
  const { active, open } = useDesk();
  const [expanded, setExpanded] = useState(false);
  const shown = expanded ? changes : changes.slice(0, FIRST_SHOWN);
  const trail = changes.map(change => change.after).filter((after): after is Passage => after !== null);
  const counts = (Object.keys(LABELS) as Change["kind"][])
    .map(kind => ({ kind, count: changes.filter(change => change.kind === kind).length }))
    .filter(({ count }) => count);
  return (
    <>
      <p className="change-counts">
        {counts.map(({ kind, count }) => <span key={kind} data-kind={kind}>{LABELS[kind]} <b>{count}</b></span>)}
      </p>
      <ol className="changes">
        {shown.map((change, index) => {
          const { before, after } = change;
          const body = (
            <>
              <span className="change-text">
                {diffWords(before?.text ?? "", after?.text ?? "").map((piece, at) => (
                  piece.kind === "same" ? <span key={at}>{piece.text} </span>
                    : piece.kind === "old" ? <del key={at}>{piece.text}{" "}</del>
                      : <ins key={at}>{piece.text}{" "}</ins>
                ))}
              </span>
              <small>{LABELS[change.kind]} · {after ? placeOf(after) : `${placeOf(before!)}, bản trước`}</small>
            </>
          );
          return (
            <li key={index} data-active={after !== null && after === active}>
              {after
                ? <button type="button" className="change" onClick={() => open(after, trail)}>{body}</button>
                : <div className="change">{body}</div>}
            </li>
          );
        })}
      </ol>
      {changes.length > shown.length && (
        <button type="button" className="link more" onClick={() => setExpanded(true)}>Thêm {changes.length - shown.length} thay đổi</button>
      )}
    </>
  );
}

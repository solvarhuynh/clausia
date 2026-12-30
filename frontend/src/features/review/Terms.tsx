import { useState } from "react";
import type { KeyTerm } from "../../types/contract";
import { useDesk } from "../../components/desk";

const KINDS = { money: "Số tiền", date: "Ngày", duration: "Thời hạn", percent: "Tỷ lệ" } as const;
const FIRST_SHOWN = 6;

export function Terms({ terms }: { terms: KeyTerm[] }) {
  return (
    <div className="terms">
      {(Object.keys(KINDS) as KeyTerm["kind"][]).map(kind => (
        <Group key={kind} label={KINDS[kind]} terms={terms.filter(term => term.kind === kind)} />
      ))}
    </div>
  );
}

function Group({ label, terms }: { label: string; terms: KeyTerm[] }) {
  const { active, open } = useDesk();
  const [expanded, setExpanded] = useState(false);
  if (!terms.length) return null;
  const shown = expanded ? terms : terms.slice(0, FIRST_SHOWN);
  const trail = terms.map(term => term.source);
  return (
    <section>
      <h3>{label} <span>{terms.length}</span></h3>
      <ul>
        {shown.map((term, index) => (
          <li key={index}>
            <button type="button" aria-current={term.source === active || undefined} onClick={() => open(term.source, trail)}>
              <strong>{term.value}</strong>
              <span>{term.source.text}</span>
            </button>
          </li>
        ))}
      </ul>
      {terms.length > shown.length && (
        <button type="button" className="link more" onClick={() => setExpanded(true)}>Thêm {terms.length - shown.length}</button>
      )}
    </section>
  );
}

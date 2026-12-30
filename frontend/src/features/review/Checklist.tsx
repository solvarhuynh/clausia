import { useState } from "react";
import type { CheckItem } from "../../types/contract";
import { Strip } from "../../components/ClauseMap";
import { useDesk } from "../../components/desk";
import { PassageList } from "../../components/PassageList";

/** Mục có câu chữ khớp thì mở ra đọc được; mục không thấy gom xuống cuối để không lẫn vào. */
export function Checklist({ items }: { items: CheckItem[] }) {
  const { positionOf, highlight } = useDesk();
  const [opened, setOpened] = useState<string | null>(null);
  const found = items.filter(item => item.matches.length);
  const missing = items.filter(item => !item.matches.length);
  return (
    <>
      <ul className="checks">
        {found.map(item => {
          const open = opened === item.id;
          return (
            <li key={item.id} data-open={open}>
              <button type="button" className="check" aria-expanded={open} onClick={() => {
                setOpened(open ? null : item.id);
                if (!open) highlight(item.matches[0], item.matches);
              }}>
                <span className="check-label">{item.label}</span>
                <Strip marks={item.matches.map(positionOf)} />
                <small>{item.why}</small>
              </button>
              {open && <PassageList passages={item.matches} title={item.label} />}
            </li>
          );
        })}
      </ul>
      {missing.length > 0 && (
        <p className="hint missing">
          Không thấy câu chữ khớp: {missing.map(item => item.label.toLowerCase()).join(", ")}. Có thể được viết cách khác.
        </p>
      )}
    </>
  );
}

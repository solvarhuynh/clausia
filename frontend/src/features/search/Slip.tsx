import { useEffect, useRef, useState } from "react";
import type { Saved } from "../../types/contract";
import { placeOf } from "../../utils/clauses";
import { Close } from "../../components/icons";

interface Props {
  fileName: string;
  items: Saved[];
  onRemove: (item: Saved) => void;
  onClose: () => void;
}

/** Phiếu các đoạn đã lưu, để in ra hoặc chép đi. */
export function Slip({ fileName, items, onRemove, onClose }: Props) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [copied, setCopied] = useState("");

  useEffect(() => dialog.current?.showModal(), []);
  useEffect(() => { if (!items.length) dialog.current?.close(); }, [items]);

  async function copy() {
    const text = [fileName, ...items.map(({ title, passage }) => `${title} (${placeOf(passage).toLowerCase()})\n“${passage.text}”`)].join("\n\n");
    setCopied(await navigator.clipboard.writeText(text).then(() => "Đã chép", () => "Không chép được"));
    setTimeout(() => setCopied(""), 1600);
  }

  return (
    <dialog className="slip" ref={dialog} aria-labelledby="slip-title" onClose={onClose}
      onClick={event => { if (event.target === dialog.current) dialog.current.close(); }}>
      <div className="slip-actions">
        <button type="button" className="button button-green" onClick={() => window.print()}>In</button>
        <button type="button" className="button button-outline" onClick={copy}>{copied || "Chép tất cả"}</button>
        <button type="button" className="icon-button" onClick={() => dialog.current?.close()} aria-label="Đóng" title="Đóng"><Close /></button>
      </div>
      <div className="slip-window">
        <div className="slip-paper">
          <h2 id="slip-title">Cần xem lại trước khi ký</h2>
          <p translate="no">{fileName}</p>
          <ol>
            {items.map(item => (
              <li key={`${item.title}-${item.passage.page_number}-${item.passage.start}-${item.passage.end}`}>
                <div><strong>{item.title}</strong><span>{placeOf(item.passage)}</span></div>
                <blockquote>{item.passage.text}</blockquote>
                <button type="button" className="link" onClick={() => onRemove(item)}>Bỏ</button>
              </li>
            ))}
          </ol>
        </div>
      </div>
    </dialog>
  );
}

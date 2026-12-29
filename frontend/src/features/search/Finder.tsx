import { forwardRef } from "react";
import type { Mode } from "../../types/contract";
import { ArrowRight, Close, Search } from "../../components/icons";

const COPY = {
  search: { label: "Từ khóa", placeholder: "Tìm từ khóa khác…", action: "Tìm", maxLength: 200 },
  ask: { label: "Câu hỏi", placeholder: "Hỏi về hợp đồng này…", action: "Hỏi", maxLength: 500 }
} as const;

interface Props {
  mode: Mode;
  text: string;
  busy: boolean;
  onMode: (mode: Mode) => void;
  onText: (text: string) => void;
  onSubmit: () => void;
  onCancel: () => void;
}

export const Finder = forwardRef<HTMLTextAreaElement, Props>(function Finder(
  { mode, text, busy, onMode, onText, onSubmit, onCancel }, ref
) {
  const copy = COPY[mode];
  return (
    <form className="finder" onSubmit={event => { event.preventDefault(); onSubmit(); }}>
      <fieldset className="modes" data-mode={mode}>
        <legend className="visually-hidden">Cách tra cứu</legend>
        {([["search", "Điều khoản"], ["ask", "Hỏi AI"]] as const).map(([value, label]) => (
          <label key={value}>
            <input type="radio" name="mode" value={value} checked={mode === value} onChange={() => onMode(value)} />
            <span>{label}</span>
          </label>
        ))}
      </fieldset>
      <div className="field">
        {mode === "search" && <Search />}
        <textarea ref={ref} name="query" rows={1} value={text} maxLength={copy.maxLength} autoComplete="off"
          spellCheck={false} aria-label={copy.label} placeholder={copy.placeholder}
          onChange={event => onText(event.target.value)}
          onKeyDown={event => {
            // Bộ gõ tiếng Việt dùng Enter để chốt từ, nên bỏ qua khi đang ghép dấu.
            if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
              event.preventDefault();
              onSubmit();
            }
            if (event.key === "Escape" && busy) onCancel();
          }} />
        {/* `key` khác nhau để cú bấm Dừng không biến thành submit khi nút đổi vai. */}
        {busy
          ? <button key="stop" type="button" className="go" aria-label="Dừng" title="Dừng" onClick={onCancel}><Close /></button>
          : <button key="go" type="submit" className="go" data-ready={Boolean(text.trim())} aria-label={copy.action} title={copy.action}><ArrowRight /></button>}
      </div>
    </form>
  );
});

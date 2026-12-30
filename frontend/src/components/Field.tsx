import { forwardRef } from "react";
import { ArrowRight, Close, Search } from "./icons";

interface Props {
  label: string;
  placeholder: string;
  action: string;
  maxLength: number;
  text: string;
  busy: boolean;
  search?: boolean;
  onText: (text: string) => void;
  onSubmit: () => void;
  onCancel: () => void;
}

/** Ô nhập kèm nút gửi; khi đang chạy, nút đổi thành Dừng. */
export const Field = forwardRef<HTMLTextAreaElement, Props>(function Field(
  { label, placeholder, action, maxLength, text, busy, search = false, onText, onSubmit, onCancel }, ref
) {
  return (
    <form className="field" onSubmit={event => { event.preventDefault(); onSubmit(); }}>
      {search && <Search />}
      <textarea ref={ref} name="query" rows={1} value={text} maxLength={maxLength} autoComplete="off"
        spellCheck={false} aria-label={label} placeholder={placeholder}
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
        : <button key="go" type="submit" className="go" data-ready={Boolean(text.trim())} aria-label={action} title={action}><ArrowRight /></button>}
    </form>
  );
});

import { useRef, useState } from "react";
import { ACCEPT, checkFile } from "../utils/contract";

/** Chọn phiên bản trước của hợp đồng. Tệp không hợp lệ được báo ngay, chưa gửi đi đâu. */
export function PreviousPicker({ label, onPick }: { label: string; onPick: (file: File) => void }) {
  const input = useRef<HTMLInputElement>(null);
  const [error, setError] = useState("");
  return (
    <div className="previous-picker">
      <input ref={input} type="file" accept={ACCEPT} hidden aria-label="Phiên bản trước" onChange={event => {
        const file = event.target.files?.[0];
        event.target.value = "";
        if (!file) return;
        const problem = checkFile(file);
        setError(problem);
        if (!problem) onPick(file);
      }} />
      <button type="button" className="button button-green" onClick={() => input.current?.click()}>{label}</button>
      {error && <p className="hint" role="alert" data-error="true">{error}</p>}
    </div>
  );
}

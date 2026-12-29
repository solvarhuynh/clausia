import { useEffect, useState } from "react";
import type { Mode } from "../../types/contract";

export function Waiting({ mode }: { mode: Mode }) {
  const [seconds, setSeconds] = useState(0);
  useEffect(() => {
    const started = Date.now();
    const timer = setInterval(() => setSeconds(Math.floor((Date.now() - started) / 1000)), 1000);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="waiting">
      <p className="visually-hidden" role="status">{mode === "search" ? "Đang tìm…" : "Đang đọc hợp đồng…"}</p>
      <div aria-hidden="true"><i /><i /><i /><i /></div>
      {seconds >= 3 && (
        <p className="hint">
          {Math.floor(seconds / 60)}:{String(seconds % 60).padStart(2, "0")}
          {mode === "ask" && seconds >= 8 && ", câu đầu tiên có thể mất vài phút"}
        </p>
      )}
    </div>
  );
}

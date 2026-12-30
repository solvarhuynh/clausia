import { useEffect, useState } from "react";

/** `slow` dành cho việc phải chờ LLM. */
export function Waiting({ label, slow = false }: { label: string; slow?: boolean }) {
  const [seconds, setSeconds] = useState(0);
  useEffect(() => {
    const started = Date.now();
    const timer = setInterval(() => setSeconds(Math.floor((Date.now() - started) / 1000)), 1000);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="waiting">
      <p className="visually-hidden" role="status">{label}</p>
      <div aria-hidden="true"><i /><i /><i /><i /></div>
      {seconds >= 3 && (
        <p className="hint">
          {Math.floor(seconds / 60)}:{String(seconds % 60).padStart(2, "0")}
          {slow && seconds >= 8 && ", câu đầu tiên có thể mất vài phút"}
        </p>
      )}
    </div>
  );
}

import { useEffect, useState } from "react";

export const messageOf = (failure: unknown) => (failure instanceof Error ? failure.message : "Hãy thử gửi lại.");

/** Chạy `load` khi `ready`, chạy lại khi `key` đổi, và hủy yêu cầu cũ. Nhớ kết quả của `key` hiện tại. */
export function useRequest<T>(ready: boolean, key: unknown, load: (signal: AbortSignal) => Promise<T>) {
  const [result, setResult] = useState<{ key: unknown; data?: T; error?: string } | null>(null);
  const [attempt, setAttempt] = useState(0);
  const done = result !== null && result.key === key;

  useEffect(() => {
    if (!ready || done) return;
    const controller = new AbortController();
    load(controller.signal).then(
      data => { if (!controller.signal.aborted) setResult({ key, data }); },
      failure => { if (!controller.signal.aborted) setResult({ key, error: messageOf(failure) }); }
    );
    return () => controller.abort();
  // `load` được tạo lại ở mỗi lần vẽ; `key` mới là thứ quyết định khi nào chạy lại.
  }, [ready, key, done, attempt]);

  return {
    data: done ? result.data : undefined,
    error: done ? result.error : undefined,
    retry: () => { setResult(null); setAttempt(count => count + 1); }
  };
}

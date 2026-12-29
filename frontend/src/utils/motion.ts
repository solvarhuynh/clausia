import { flushSync } from "react-dom";

const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");

export const scrollBehavior = (): ScrollBehavior => (reduced.matches ? "auto" : "smooth");

/** Đổi màn hình bằng View Transitions; trình duyệt chưa hỗ trợ thì đổi ngay. */
export function transition(update: () => void) {
  if (reduced.matches || !("startViewTransition" in document)) return update();
  // Trình duyệt được phép bỏ hiệu ứng (tab ẩn, máy bận). Màn hình vẫn đã đổi, nên không coi là lỗi.
  const view = document.startViewTransition(() => flushSync(update));
  view.ready.catch(() => {});
  view.finished.catch(() => {});
}

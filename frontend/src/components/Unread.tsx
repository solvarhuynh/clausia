import { useDesk } from "./desk";

const MAX_PAGES = 12;

/** Trang scan chưa đọc được. Không nói ra thì "không thấy" dễ bị hiểu là hợp đồng không có. */
export function Unread({ pages, previous = false }: { pages: number[]; previous?: boolean }) {
  const { openPage } = useDesk();
  if (!pages.length) return null;
  const shown = pages.slice(0, MAX_PAGES);
  return (
    <p className="hint unread">
      {previous ? "Bản trước, chưa đọc được vì cần OCR: trang " : "Chưa đọc được vì cần OCR: trang "}
      {previous ? shown.join(", ") : shown.map(page => (
        <button type="button" key={page} onClick={() => openPage(page)}>{page}</button>
      ))}
      {pages.length > MAX_PAGES && ` và ${pages.length - MAX_PAGES} trang khác`}
    </p>
  );
}

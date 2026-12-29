import { Suspense, lazy, useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import type { ComponentType } from "react";
import type { Target } from "../../types/contract";
import { isPdf } from "../../utils/contract";
import { ArrowDown, ArrowUp, External, Minus, Plus } from "../../components/icons";
import { TextSheet } from "./TextSheet";
import type { Loaded } from "../search/Workspace";

// pdf.js nặng, chỉ tải khi người dùng mở PDF.
const PdfSheets = lazy<ComponentType<SheetsProps>>(() =>
  import("./PdfSheets").catch(() => ({ default: ViewerUnavailable })));

/** Mất mạng hoặc bản build đã đổi: báo trong khung đọc, phần tra cứu vẫn dùng được. */
function ViewerUnavailable({ onError }: SheetsProps) {
  useEffect(() => onError("Không tải được trình xem PDF. Hãy tải lại trang."), [onError]);
  return null;
}

const ZOOMS = [0.6, 0.8, 1, 1.25, 1.5, 2];
const MAX_WIDTH = 820;

export interface SheetsProps {
  file: File;
  width: number;
  target: Target | null;
  scroller: HTMLElement;
  onLoaded: (loaded: Loaded) => void;
  onPage: (page: number) => void;
  onLocated: (found: boolean) => void;
  onError: (message: string) => void;
}

interface Props {
  file: File;
  target: Target | null;
  position: number;
  total: number;
  onStep: (step: 1 | -1) => void;
  onLoaded: (loaded: Loaded) => void;
}

export function DocumentView({ file, target, position, total, onStep, onLoaded }: Props) {
  const [scroller, setScroller] = useState<HTMLElement | null>(null);
  const [fit, setFit] = useState(0);
  const [zoom, setZoom] = useState(1);
  const [pages, setPages] = useState<number | null>(null);
  const [page, setPage] = useState(1);
  const [missed, setMissed] = useState(false);
  const [error, setError] = useState("");
  const [url, setUrl] = useState("");
  const center = useRef<number | null>(null);
  const width = Math.round(fit * zoom);

  useEffect(() => {
    if (!isPdf(file)) return;
    const created = URL.createObjectURL(new Blob([file], { type: "application/pdf" }));
    setUrl(created);
    return () => URL.revokeObjectURL(created);
  }, [file]);

  useLayoutEffect(() => {
    if (!scroller) return;
    const measure = () => {
      const gutter = scroller.clientWidth < 600 ? 16 : 48;
      setFit(Math.min(MAX_WIDTH, scroller.clientWidth - gutter * 2));
    };
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(scroller);
    return () => observer.disconnect();
  }, [scroller]);

  // Giữ nguyên chỗ đang đọc khi phóng to hoặc thu nhỏ.
  useLayoutEffect(() => {
    if (!scroller || center.current === null) return;
    scroller.scrollTop = center.current * scroller.scrollHeight - scroller.clientHeight / 2;
    scroller.scrollLeft = (scroller.scrollWidth - scroller.clientWidth) / 2;
    center.current = null;
  }, [scroller, width]);

  function changeZoom(step: 1 | -1) {
    const next = ZOOMS[ZOOMS.indexOf(zoom) + step];
    if (!next || !scroller) return;
    center.current = (scroller.scrollTop + scroller.clientHeight / 2) / scroller.scrollHeight;
    setZoom(next);
  }

  const loaded = useCallback((result: Loaded) => {
    setPages(result.pages);
    onLoaded(result);
  }, [onLoaded]);
  // Không vẽ được tệp thì phần tra cứu vẫn chạy.
  const failed = useCallback((message: string) => {
    setError(message);
    onLoaded({ language: "en", pages: null, length: 0 });
  }, [onLoaded]);
  const located = useCallback((found: boolean) => setMissed(!found), []);

  useEffect(() => setMissed(false), [target]);

  const Sheets = isPdf(file) ? PdfSheets : TextSheet;
  return (
    <section className="desk" aria-label="Hợp đồng">
      <div className="desk-scroll" ref={setScroller} tabIndex={0} role="region" aria-label="Nội dung hợp đồng">
        {error
          ? <div className="desk-error" role="alert"><p>{error}</p>{url && <a className="link" href={url} target="_blank" rel="noopener noreferrer">Mở tệp gốc</a>}</div>
          : scroller && width > 0 && (
            <Suspense fallback={<div className="sheets"><div className="sheet sheet-blank" style={{ width }} /></div>}>
              <Sheets file={file} width={width} target={target} scroller={scroller}
                onLoaded={loaded} onPage={setPage} onLocated={located} onError={failed} />
            </Suspense>
          )}
      </div>
      {missed && <p className="desk-note" role="status">Không tô được đoạn này. Hãy đọc cả trang.</p>}
      <div className="toolbar" role="toolbar" aria-label="Công cụ xem hợp đồng">
        {total > 0 && position >= 0 && (
          <div className="toolbar-group">
            <button type="button" className="icon-button" aria-label="Đoạn trước" title="Đoạn trước" disabled={position === 0} onClick={() => onStep(-1)}><ArrowUp /></button>
            <span aria-label={`Đoạn ${position + 1} trên ${total}`}>{position + 1}/{total}</span>
            <button type="button" className="icon-button" aria-label="Đoạn sau" title="Đoạn sau" disabled={position === total - 1} onClick={() => onStep(1)}><ArrowDown /></button>
          </div>
        )}
        {pages !== null && <div className="toolbar-group toolbar-page"><span>Trang {page}/{pages}</span></div>}
        <div className="toolbar-group">
          <button type="button" className="icon-button" aria-label="Thu nhỏ" title="Thu nhỏ" disabled={zoom === ZOOMS[0]} onClick={() => changeZoom(-1)}><Minus /></button>
          <span className="toolbar-zoom">{Math.round(zoom * 100)}%</span>
          <button type="button" className="icon-button" aria-label="Phóng to" title="Phóng to" disabled={zoom === ZOOMS[ZOOMS.length - 1]} onClick={() => changeZoom(1)}><Plus /></button>
        </div>
        {url && (
          <a className="icon-button" href={`${url}#page=${page}`} target="_blank" rel="noopener noreferrer"
            aria-label={`Mở tệp gốc ở trang ${page}`} title="Mở tệp gốc"><External /></a>
        )}
      </div>
    </section>
  );
}

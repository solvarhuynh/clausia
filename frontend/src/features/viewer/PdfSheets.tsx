import { memo, useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import type { CSSProperties } from "react";
import * as pdfjs from "pdfjs-dist";
import type { PDFPageProxy } from "pdfjs-dist";
import workerUrl from "pdfjs-dist/build/pdf.worker.min.mjs?url";
import type { Target } from "../../types/contract";
import { detectLanguage } from "../../utils/contract";
import { locatePassage } from "../../utils/locate";
import { scrollBehavior } from "../../utils/motion";
import type { SheetsProps } from "./DocumentView";

pdfjs.GlobalWorkerOptions.workerSrc = workerUrl;

const LANGUAGE_PAGES = 3;
const MAX_CANVAS_PIXELS = 16_000_000;

interface Box { left: number; top: number; width: number; height: number }

const pageText = async (page: PDFPageProxy) =>
  (await page.getTextContent()).items.map(item => ("str" in item ? item.str : "")).join(" ");

export default function PdfSheets({ file, width, target, scroller, onLoaded, onPage, onLocated, onError }: SheetsProps) {
  const [pages, setPages] = useState<PDFPageProxy[]>([]);
  const list = useRef<HTMLDivElement>(null);

  useEffect(() => {
    let cancelled = false;
    let task: pdfjs.PDFDocumentLoadingTask | undefined;
    async function load() {
      const data = await file.arrayBuffer();
      if (cancelled) return;
      task = pdfjs.getDocument({ data, isEvalSupported: false });
      const pdf = await task.promise;
      const loaded = await Promise.all(Array.from({ length: pdf.numPages }, (_, index) => pdf.getPage(index + 1)));
      const opening = await Promise.all(loaded.slice(0, LANGUAGE_PAGES).map(pageText));
      if (cancelled) return;
      setPages(loaded);
      onLoaded({ language: detectLanguage(opening.join(" ")), pages: pdf.numPages, length: 0 });
    }
    load().catch(error => {
      if (cancelled) return;
      onError(error?.name === "PasswordException" ? "PDF có mật khẩu. Hãy mở khóa rồi chọn lại." : "Không hiển thị được PDF này.");
    });
    return () => { cancelled = true; task?.destroy(); };
  }, [file, onLoaded, onError]);

  // Đưa trang vào tầm nhìn trước; trang tự cuộn tới đoạn được tô khi đã đọc xong lớp chữ.
  useLayoutEffect(() => {
    if (!target?.page) return;
    const sheet = list.current?.children[target.page - 1];
    if (!sheet) return;
    const offset = sheet.getBoundingClientRect().top - scroller.getBoundingClientRect().top;
    const far = Math.abs(offset) > scroller.clientHeight * 2;
    if (far) scroller.scrollBy({ top: offset - 24, behavior: "auto" });
    else if (!target.passage) scroller.scrollBy({ top: offset - 24, behavior: scrollBehavior() });
  }, [target, pages, scroller]);

  const reveal = useCallback((top: number | null) => {
    onLocated(top !== null);
    if (top !== null) scroller.scrollBy({ top: top - scroller.getBoundingClientRect().top - scroller.clientHeight * 0.3, behavior: scrollBehavior() });
  }, [onLocated, scroller]);

  if (!pages.length) return <div className="sheets"><div className="sheet sheet-blank" style={{ width }} /></div>;
  return (
    <div className="sheets" ref={list}>
      {pages.map(page => (
        <PdfSheet key={page.pageNumber} page={page} width={width} scroller={scroller}
          target={target?.page === page.pageNumber && target.passage ? target : null} onPage={onPage} onReveal={reveal} />
      ))}
    </div>
  );
}

interface SheetProps {
  page: PDFPageProxy;
  width: number;
  scroller: HTMLElement;
  target: Target | null;
  onPage: (page: number) => void;
  onReveal: (top: number | null) => void;
}

const PdfSheet = memo(function PdfSheet({ page, width, scroller, target, onPage, onReveal }: SheetProps) {
  const natural = page.getViewport({ scale: 1 });
  const scale = width / natural.width;
  const sheet = useRef<HTMLDivElement>(null);
  const picture = useRef<HTMLDivElement>(null);
  const words = useRef<HTMLDivElement>(null);
  const revealed = useRef(0);
  const [near, setNear] = useState(false);
  const [layer, setLayer] = useState<pdfjs.TextLayer | null>(null);
  const [boxes, setBoxes] = useState<Box[]>([]);

  useEffect(() => {
    const element = sheet.current!;
    const rendering = new IntersectionObserver(([entry]) => setNear(entry.isIntersecting), { root: scroller, rootMargin: "100% 0px" });
    const reading = new IntersectionObserver(([entry]) => { if (entry.isIntersecting) onPage(page.pageNumber); }, { root: scroller, rootMargin: "-50% 0px" });
    rendering.observe(element);
    reading.observe(element);
    return () => { rendering.disconnect(); reading.disconnect(); };
  }, [page, scroller, onPage]);

  useEffect(() => {
    if (!near) {
      picture.current?.replaceChildren();
      words.current?.replaceChildren();
      setLayer(null);
      return;
    }
    let cancelled = false;
    const density = Math.min(window.devicePixelRatio || 1, Math.sqrt(MAX_CANVAS_PIXELS / (natural.width * natural.height)) / scale);
    const viewport = page.getViewport({ scale: scale * density });
    const canvas = document.createElement("canvas");
    canvas.width = Math.floor(viewport.width);
    canvas.height = Math.floor(viewport.height);
    const drawing = page.render({ canvasContext: canvas.getContext("2d")!, viewport });
    // Chỉ thay ảnh cũ khi ảnh mới đã vẽ xong để trang không chớp trắng lúc đổi cỡ.
    drawing.promise.then(() => { if (!cancelled) picture.current?.replaceChildren(canvas); }, () => undefined);

    async function layText() {
      const content = await page.getTextContent();
      if (cancelled || !words.current) return;
      const container = document.createElement("div");
      container.className = "textLayer";
      words.current.replaceChildren(container);
      const next = new pdfjs.TextLayer({ textContentSource: content, container, viewport: page.getViewport({ scale }) });
      await next.render();
      if (!cancelled) setLayer(next);
    }
    layText().catch(() => undefined);
    return () => { cancelled = true; drawing.cancel(); };
  }, [near, page, scale, natural.width, natural.height]);

  useLayoutEffect(() => {
    if (!layer || !target?.passage) {
      setBoxes([]);
      return;
    }
    const frame = sheet.current!.getBoundingClientRect();
    const found = highlightBoxes(layer, target.passage, frame);
    setBoxes(found);
    if (revealed.current === target.key) return;
    revealed.current = target.key;
    onReveal(found.length ? frame.top + (found[0].top / 100) * frame.height : null);
  }, [layer, target, onReveal]);

  return (
    <div className="sheet sheet-page" ref={sheet} role="group" aria-label={`Trang ${page.pageNumber}`}
      style={{ width, aspectRatio: `${natural.width} / ${natural.height}`, "--scale-factor": scale } as CSSProperties}>
      <div className="sheet-picture" ref={picture} />
      <div className="sheet-marks" aria-hidden="true" key={target?.key}>
        {boxes.map((box, index) => (
          <i key={index} style={{ left: `${box.left}%`, top: `${box.top}%`, width: `${box.width}%`, height: `${box.height}%`, "--i": index } as CSSProperties} />
        ))}
      </div>
      <div className="sheet-words" ref={words} />
    </div>
  );
});

/** Khung của đoạn trích theo phần trăm trang, gộp các mảnh chữ cùng dòng. */
function highlightBoxes(layer: pdfjs.TextLayer, passage: NonNullable<Target["passage"]>, frame: DOMRect): Box[] {
  const strings = layer.textContentItemsStr;
  const ranges = locatePassage(strings.join(""), passage);
  const lines: { left: number; top: number; right: number; bottom: number }[] = [];
  let offset = 0;
  strings.forEach((text, index) => {
    const start = offset;
    offset += text.length;
    const node = layer.textDivs[index]?.firstChild;
    if (!node) return;
    for (const range of ranges) {
      const from = Math.max(range.start - start, 0);
      const to = Math.min(range.end - start, text.length);
      if (from >= to) continue;
      const selection = document.createRange();
      selection.setStart(node, from);
      selection.setEnd(node, to);
      const rect = selection.getBoundingClientRect();
      if (!rect.width || !rect.height) continue;
      const line = lines[lines.length - 1];
      const middle = (rect.top + rect.bottom) / 2;
      if (line && middle > line.top && middle < line.bottom && rect.left - line.right < rect.height * 2 && rect.left >= line.left) {
        line.right = Math.max(line.right, rect.right);
        line.top = Math.min(line.top, rect.top);
        line.bottom = Math.max(line.bottom, rect.bottom);
      } else lines.push({ left: rect.left, top: rect.top, right: rect.right, bottom: rect.bottom });
    }
  });
  return lines.map(line => ({
    left: ((line.left - frame.left) / frame.width) * 100,
    top: ((line.top - frame.top) / frame.height) * 100,
    width: ((line.right - line.left) / frame.width) * 100,
    height: ((line.bottom - line.top) / frame.height) * 100
  }));
}

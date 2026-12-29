import { useEffect, useLayoutEffect, useRef, useState } from "react";
import type { CSSProperties } from "react";
import { detectLanguage } from "../../utils/contract";
import { toUtf16Offset } from "../../utils/locate";
import { scrollBehavior } from "../../utils/motion";
import type { SheetsProps } from "./DocumentView";

export function TextSheet({ file, width, target, onLoaded, onError }: SheetsProps) {
  const [text, setText] = useState<string | null>(null);
  const mark = useRef<HTMLElement>(null);
  const passage = target?.passage;

  useEffect(() => {
    let cancelled = false;
    file.text().then(
      raw => { const content = raw.normalize("NFC"); if (!cancelled) { setText(content); onLoaded({ language: detectLanguage(content.slice(0, 20_000)), pages: null, length: [...content].length }); } },
      () => { if (!cancelled) onError("Không đọc được tệp. Hãy chọn lại."); }
    );
    return () => { cancelled = true; };
  }, [file, onLoaded, onError]);

  useLayoutEffect(() => {
    mark.current?.scrollIntoView({ block: "center", behavior: scrollBehavior() });
  }, [target, text]);

  const start = text !== null && passage ? toUtf16Offset(text, passage.start) : 0;
  const end = text !== null && passage ? start + passage.text.length : 0;
  return (
    <div className="sheets">
      <article className="sheet sheet-text" style={{ width, "--sheet": `${width}px` } as CSSProperties} aria-busy={text === null}>
        {text !== null && (passage
          ? <>{text.slice(0, start)}<mark key={target.key} ref={mark} className="ink-mark">{text.slice(start, end)}</mark>{text.slice(end)}</>
          : text)}
      </article>
    </div>
  );
}

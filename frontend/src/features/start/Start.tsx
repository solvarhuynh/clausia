import { useEffect, useRef, useState } from "react";
import sample from "../../assets/sample-contract.txt?raw";
import { ClauseMap } from "../../components/ClauseMap";
import type { ClauseRow } from "../../components/ClauseMap";
import { Logo } from "../../components/Logo";

const paragraphs = sample.trim().split(/\n\n/);

// Vị trí lấy từ chính hợp đồng mẫu, không phải số liệu minh họa.
const DEMO = [
  { label: "Chấm dứt", heading: "Termination." },
  { label: "Gia hạn", heading: "Term and renewal." },
  { label: "Thanh toán", heading: "Fees and payment." },
  { label: "Trách nhiệm", heading: "Limitation of liability." }
].map(({ label, heading }) => ({
  label,
  paragraph: paragraphs.findIndex(text => text.includes(heading)),
  at: sample.indexOf(heading) / sample.length
}));

const rows: ClauseRow[] = DEMO.map(({ label, paragraph, at }) => ({
  label, state: "found", marks: [at], place: `Điều ${paragraphs[paragraph].match(/^\d+/)}`
}));

interface Props {
  error: string;
  dragging: boolean;
  onPick: () => void;
  onOpen: (file: File) => void;
}

export function Start({ error, dragging, onPick, onOpen }: Props) {
  const [active, setActive] = useState(DEMO[0].label);
  const [offset, setOffset] = useState(0);
  const sheet = useRef<HTMLDivElement>(null);
  const marked = useRef<HTMLParagraphElement>(null);
  const paragraph = DEMO.find(item => item.label === active)!.paragraph;

  // Trượt tờ hợp đồng để điều khoản đang chọn nằm ở phần trên của khung.
  useEffect(() => {
    const place = () => {
      if (!sheet.current || !marked.current) return;
      const longest = sheet.current.scrollHeight - sheet.current.clientHeight;
      setOffset(Math.max(0, Math.min(longest, marked.current.offsetTop - sheet.current.clientHeight * 0.2)));
    };
    place();
    document.fonts.ready.then(place);
    window.addEventListener("resize", place);
    return () => window.removeEventListener("resize", place);
  }, [active]);

  return (
    <main className="start" data-dragging={dragging}>
      <header><Logo /></header>
      <div className="start-copy">
        <h1>Đọc kỹ.<br />Rồi ký.</h1>
        <p>Tìm điều khoản, đặt câu hỏi, xem đúng chỗ trong bản gốc.</p>
        <div className="start-actions">
          <button type="button" className="button button-green button-large" onClick={onPick}>Chọn hợp đồng</button>
          <button type="button" className="button button-outline button-large"
            onClick={() => onOpen(new File([sample], "hop-dong-mau.txt", { type: "text/plain" }))}>Dùng bản mẫu</button>
        </div>
        <p className="start-note" role={error ? "alert" : undefined} data-error={Boolean(error)}>
          {error || <>PDF hoặc TXT, tối đa 8&nbsp;MiB</>}
        </p>
      </div>
      <section className="demo" aria-label="Xem thử trên hợp đồng mẫu">
        <div className="demo-sheet" ref={sheet}>
          <div style={{ transform: `translateY(${-offset}px)` }}>
            {paragraphs.map((text, index) => (
              <p key={index} ref={index === paragraph ? marked : undefined}>
                {index === paragraph ? <mark className="ink-mark">{text}</mark> : text}
              </p>
            ))}
          </div>
        </div>
        <div className="demo-map card"><ClauseMap rows={rows} active={active} onSelect={setActive} /></div>
        <div className="demo-drop" aria-hidden="true">Thả vào đây</div>
      </section>
      <p className="start-legal">Hỗ trợ đọc hợp đồng, không thay tư vấn pháp lý.</p>
    </main>
  );
}

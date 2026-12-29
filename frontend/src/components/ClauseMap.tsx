import type { CSSProperties } from "react";

export interface ClauseRow {
  label: string;
  state: "waiting" | "found" | "empty";
  /** Vị trí trong hợp đồng, từ 0 (đầu) tới 1 (cuối). Đoạn khớp nhất đứng trước. */
  marks: number[];
  /** Bỏ trống khi tệp không có số trang. */
  place?: string;
}

/** Hợp đồng thu lại thành một dải ngang, mỗi vạch là một đoạn khớp. */
export function Strip({ marks, active = 0 }: { marks: number[]; active?: number }) {
  return (
    <span className="strip" aria-hidden="true">
      {marks.map((at, index) => (
        <i key={index} data-active={index === active} style={{ left: `${at * 100}%`, "--i": index } as CSSProperties} />
      ))}
    </span>
  );
}

interface Props {
  rows: ClauseRow[];
  active?: string;
  onSelect: (label: string) => void;
}

export function ClauseMap({ rows, active, onSelect }: Props) {
  return (
    <ul className="map">
      {rows.map(row => (
        <li key={row.label}>
          <button type="button" data-state={row.state} disabled={row.state !== "found"}
            aria-pressed={active === undefined ? undefined : active === row.label} onClick={() => onSelect(row.label)}>
            <span className="map-label">{row.label}</span>
            <Strip marks={row.marks} />
            {row.state === "empty" ? <span className="map-place">Không thấy từ khóa</span>
              : row.place !== undefined && <span className="map-place">{row.place}</span>}
          </button>
        </li>
      ))}
    </ul>
  );
}

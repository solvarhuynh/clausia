import { createContext, useContext } from "react";
import type { Passage, Saved } from "../types/contract";

/** Hợp đồng đang mở, để mọi danh sách đoạn trích cùng điều khiển một khung đọc. */
export interface Desk {
  fileName: string;
  active: Passage | null;
  saved: Saved[];
  /** Vị trí của đoạn trong hợp đồng, từ 0 tới 1. */
  positionOf: (passage: Passage) => number;
  /** Tô đoạn trong khung đọc. `trail` là các đoạn mà nút trước/sau đi qua. */
  highlight: (passage: Passage | null, trail: Passage[]) => void;
  /** Giống `highlight`, và trên màn hình hẹp thì chuyển sang khung đọc. */
  open: (passage: Passage, trail: Passage[]) => void;
  openPage: (page: number) => void;
  toggleSaved: (item: Saved) => void;
}

export const DeskContext = createContext<Desk | null>(null);

export function useDesk() {
  const desk = useContext(DeskContext);
  if (!desk) throw new Error("useDesk phải nằm trong DeskContext.");
  return desk;
}

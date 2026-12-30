import type { Entry, Passage } from "../types/contract";
import type { Language } from "./contract";

export interface Clause {
  label: string;
  query: Record<Language, string>;
  /** Câu hỏi cho trợ lý. Bộ chọn chức năng tự đổi từ khóa sang ngôn ngữ của hợp đồng. */
  question?: string;
}

// Tìm kiếm so khớp từng từ, nên từ khóa phải cùng ngôn ngữ với hợp đồng.
export const CLAUSES: Clause[] = [
  { label: "Chấm dứt", query: { en: "termination terminate", vi: "chấm dứt hợp đồng" }, question: "Cần báo trước bao lâu để chấm dứt?" },
  { label: "Gia hạn", query: { en: "renewal renews renew", vi: "gia hạn thời hạn" }, question: "Hợp đồng có tự động gia hạn không?" },
  { label: "Thanh toán", query: { en: "payment fees invoice", vi: "thanh toán phí" }, question: "Chậm thanh toán thì bị xử lý thế nào?" },
  { label: "Trách nhiệm", query: { en: "liability damages", vi: "trách nhiệm bồi thường" }, question: "Mức bồi thường tối đa là bao nhiêu?" },
  { label: "Bảo mật", query: { en: "confidential information", vi: "bảo mật thông tin" }, question: "Nghĩa vụ bảo mật kéo dài bao lâu?" },
  { label: "Sở hữu trí tuệ", query: { en: "intellectual property ownership", vi: "sở hữu trí tuệ" } },
  { label: "Chuyển nhượng", query: { en: "assignment assign", vi: "chuyển nhượng" } },
  { label: "Luật áp dụng", query: { en: "governing law", vi: "luật áp dụng" } },
  { label: "Tranh chấp", query: { en: "dispute arbitration jurisdiction", vi: "giải quyết tranh chấp" } }
];

export const clauseOf = (entry: Entry) => CLAUSES.find(clause => Object.values(clause.query).includes(entry.query));

export const placeOf = (passage: Passage) =>
  passage.page_number !== null ? `Trang ${passage.page_number}` : `Ký tự ${passage.start + 1}–${passage.end}`;

/** Cùng một chỗ trong hợp đồng, dù đến từ hai lần tra khác nhau. */
export const samePlace = (a: Passage, b: Passage) =>
  a.page_number === b.page_number && a.start === b.start && a.end === b.end;

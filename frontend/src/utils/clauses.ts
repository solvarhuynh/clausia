import type { Entry, Passage } from "../types/contract";
import type { Language } from "./contract";

type Both = Record<Language, string>;

export interface Clause {
  label: string;
  query: Both;
  /** Câu hỏi đi kèm; hợp đồng viết bằng tiếng nào thì gửi câu hỏi bằng tiếng đó. */
  question?: Both;
}

// Tìm kiếm so khớp từng từ, nên từ khóa phải cùng ngôn ngữ với hợp đồng.
export const CLAUSES: Clause[] = [
  { label: "Chấm dứt", query: { en: "termination terminate", vi: "chấm dứt hợp đồng" }, question: { vi: "Cần báo trước bao lâu để chấm dứt?", en: "How much notice is required to terminate?" } },
  { label: "Gia hạn", query: { en: "renewal renews renew", vi: "gia hạn thời hạn" }, question: { vi: "Hợp đồng có tự động gia hạn không?", en: "Does the agreement renew automatically?" } },
  { label: "Thanh toán", query: { en: "payment fees invoice", vi: "thanh toán phí" }, question: { vi: "Chậm thanh toán thì bị xử lý thế nào?", en: "What happens if payment is late?" } },
  { label: "Trách nhiệm", query: { en: "liability damages", vi: "trách nhiệm bồi thường" }, question: { vi: "Mức bồi thường tối đa là bao nhiêu?", en: "What is the cap on liability?" } },
  { label: "Bảo mật", query: { en: "confidential information", vi: "bảo mật thông tin" }, question: { vi: "Nghĩa vụ bảo mật kéo dài bao lâu?", en: "How long do confidentiality obligations last?" } },
  { label: "Sở hữu trí tuệ", query: { en: "intellectual property ownership", vi: "sở hữu trí tuệ" } },
  { label: "Chuyển nhượng", query: { en: "assignment assign", vi: "chuyển nhượng" } },
  { label: "Luật áp dụng", query: { en: "governing law", vi: "luật áp dụng" } },
  { label: "Tranh chấp", query: { en: "dispute arbitration jurisdiction", vi: "giải quyết tranh chấp" } }
];

export const clauseOf = (entry: Entry) =>
  entry.mode === "search" ? CLAUSES.find(clause => Object.values(clause.query).includes(entry.query)) : undefined;

export const passagesOf = (entry: Entry): Passage[] =>
  entry.mode === "search" ? entry.data.matches : entry.data.citations;

export const placeOf = (passage: Passage) =>
  passage.page_number !== null ? `Trang ${passage.page_number}` : `Ký tự ${passage.start + 1}–${passage.end}`;

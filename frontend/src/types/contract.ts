// Khớp với src/clausia/types.py.

export interface Passage {
  text: string;
  page_number: number | null;
  start: number;
  end: number;
}

interface PageInfo {
  pdf_pages: number | null;
  pages_without_text: number[];
}

export interface SearchResult extends PageInfo {
  matches: Passage[];
}

export interface Answer extends PageInfo {
  status: "answered" | "not_found" | "unverified";
  answer: string | null;
  citations: Passage[];
  rejected_citations: number;
}

/** Một lần tra cứu trong phiên, giữ trong bộ nhớ trình duyệt để mở lại. */
export type Entry = { id: number; query: string } & (
  | { mode: "search"; data: SearchResult }
  | { mode: "ask"; data: Answer }
);

export type Mode = Entry["mode"];

/** Chỗ cần cuộn tới. `key` đổi ở mỗi lần chọn để chọn lại cùng một đoạn vẫn cuộn. */
export interface Target {
  key: number;
  page: number | null;
  passage: Passage | null;
}

/** Trích dẫn người dùng giữ lại để in hoặc chép. */
export interface Saved {
  title: string;
  passage: Passage;
}

/** Một mục nên đọc kỹ. `matches` rỗng nghĩa là không thấy câu chữ khớp, chưa chắc là thiếu. */
export interface CheckItem {
  id: string;
  label: string;
  why: string;
  matches: Passage[];
}

export interface KeyTerm {
  kind: "date" | "money" | "percent" | "duration";
  value: string;
  source: Passage;
}

/** `before` nằm trong bản cũ, `after` nằm trong bản đang mở. */
export interface Change {
  kind: "added" | "removed" | "changed";
  before: Passage | null;
  after: Passage | null;
}

/** Kết quả của `/contracts/review`. */
export interface ReviewResult extends PageInfo {
  checklist: CheckItem[];
  terms: KeyTerm[];
}

/** Kết quả của `/contracts/compare`. Trang không có lớp chữ không được so. */
export interface CompareResult extends PageInfo {
  changes: Change[];
  previous_pages_without_text: number[];
}

export type Action = "search" | "ask" | "review" | "terms" | "compare" | "help" | "decline";

/** Gửi lại các lượt trước trong trường `history` (JSON) của `/contracts/chat`. */
export interface ChatTurn {
  message: string;
  action: Action;
  query: string;
}

/** Kết quả của `/contracts/chat`. Chỉ phần ứng với `action` có dữ liệu. */
export interface ChatReply extends PageInfo {
  action: Action;
  routed_by: "model" | "rules";
  message: string;
  query: string;
  matches: Passage[];
  answer: Answer | null;
  checklist: CheckItem[];
  terms: KeyTerm[];
  changes: Change[];
  previous_pages_without_text: number[];
}

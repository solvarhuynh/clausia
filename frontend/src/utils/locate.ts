// Dò vị trí trích đoạn trong văn bản đang hiển thị. Backend đọc PDF bằng pypdf còn giao diện
// dùng pdf.js, nên hai bên khác nhau ở khoảng trắng, dấu nối và cách ghép ký tự.

export interface TextRange {
  start: number;
  end: number;
}

const MIN_LINE_KEY = 8;
const MIN_COVERAGE = 0.6;

/** Chỉ giữ chữ và số, kèm vị trí của từng ký tự trong chuỗi gốc. */
function toKey(text: string) {
  let key = "";
  const starts: number[] = [];
  const ends: number[] = [];
  let index = 0;
  for (const char of text) {
    const end = index + char.length;
    for (const part of char.normalize("NFKD").toLowerCase()) {
      if (!/[\p{L}\p{N}]/u.test(part)) continue;
      key += part;
      for (let unit = 0; unit < part.length; unit++) {
        starts.push(index);
        ends.push(end);
      }
    }
    index = end;
  }
  return { key, starts, ends };
}

/** Lần xuất hiện gần `hint` nhất, vì cùng một câu có thể lặp lại trên trang. */
function nearest(haystack: string, needle: string, hint: number) {
  let best = -1;
  for (let at = haystack.indexOf(needle); at !== -1; at = haystack.indexOf(needle, at + 1)) {
    if (best === -1 || Math.abs(at - hint) < Math.abs(best - hint)) best = at;
    else break;
  }
  return best;
}

/** Trả về mảng rỗng khi không đủ chắc chắn, để giao diện không tô nhầm chỗ. */
export function locatePassage(pageText: string, passage: { text: string; start: number }): TextRange[] {
  const page = toKey(pageText);
  const target = toKey(passage.text).key;
  if (!target) return [];
  const range = (at: number, length: number) => ({ start: page.starts[at], end: page.ends[at + length - 1] });

  const hint = passage.start * (target.length / passage.text.length);
  const whole = nearest(page.key, target, hint);
  if (whole !== -1) return [range(whole, target.length)];

  const ranges: TextRange[] = [];
  let covered = 0;
  let cursor = hint;
  for (const line of passage.text.split("\n")) {
    const key = toKey(line).key;
    if (key.length < MIN_LINE_KEY) continue;
    const at = nearest(page.key, key, cursor);
    if (at === -1) continue;
    ranges.push(range(at, key.length));
    covered += key.length;
    cursor = at + key.length;
  }
  return covered >= target.length * MIN_COVERAGE ? ranges : [];
}

/** Offset của backend đếm theo ký tự Unicode, còn chuỗi JavaScript đếm theo đơn vị UTF-16. */
export function toUtf16Offset(text: string, codePoints: number) {
  let index = 0;
  for (let count = 0; count < codePoints && index < text.length; count++) {
    index += text.codePointAt(index)! > 0xffff ? 2 : 1;
  }
  return index;
}

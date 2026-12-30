export interface Piece {
  text: string;
  kind: "same" | "old" | "new";
}

/** Bảng so từ lớn hơn mức này thì hiện nguyên hai câu, để trình duyệt không bị đứng. */
const MAX_CELLS = 1_000_000;

/** So hai câu theo từ, bằng dãy con chung dài nhất. Khác biệt khoảng trắng được bỏ qua. */
export function diffWords(before: string, after: string): Piece[] {
  const old = before.split(/\s+/).filter(Boolean);
  const now = after.split(/\s+/).filter(Boolean);
  if (old.length * now.length > MAX_CELLS) {
    return [{ text: old.join(" "), kind: "old" }, { text: now.join(" "), kind: "new" }];
  }

  // common[i][j]: độ dài dãy con chung của old[i:] và now[j:].
  const width = now.length + 1;
  const common = new Uint32Array((old.length + 1) * width);
  for (let i = old.length - 1; i >= 0; i--) {
    for (let j = now.length - 1; j >= 0; j--) {
      common[i * width + j] = old[i] === now[j]
        ? common[(i + 1) * width + j + 1] + 1
        : Math.max(common[(i + 1) * width + j], common[i * width + j + 1]);
    }
  }

  const pieces: Piece[] = [];
  const add = (word: string, kind: Piece["kind"]) => {
    const last = pieces[pieces.length - 1];
    if (last?.kind === kind) last.text += ` ${word}`;
    else pieces.push({ text: word, kind });
  };
  let i = 0;
  let j = 0;
  while (i < old.length || j < now.length) {
    if (i < old.length && j < now.length && old[i] === now[j]) {
      add(old[i++], "same");
      j++;
    } else if (j === now.length || (i < old.length && common[(i + 1) * width + j] >= common[i * width + j + 1])) {
      add(old[i++], "old");
    } else {
      add(now[j++], "new");
    }
  }
  return pieces;
}

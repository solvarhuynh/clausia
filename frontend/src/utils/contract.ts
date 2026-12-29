export const MAX_BYTES = 8 * 1024 * 1024;
export const ACCEPT = ".pdf,.txt";

export type Language = "vi" | "en";

export const isPdf = (file: File) => file.name.toLowerCase().endsWith(".pdf");

/** Lỗi thấy được ngay trên trình duyệt; backend vẫn kiểm tra lại toàn bộ. */
export function checkFile(file: File): string {
  if (!/\.(pdf|txt)$/i.test(file.name)) return "Hãy chọn tệp PDF hoặc TXT.";
  if (file.size > MAX_BYTES) return "Hãy chọn tệp không quá 8 MiB.";
  if (file.size === 0) return "Tệp này trống. Hãy chọn tệp khác.";
  return "";
}

export function detectLanguage(text: string): Language {
  const letters = text.match(/\p{L}/gu)?.length ?? 0;
  const vietnamese = text.normalize("NFC").match(/[ăđơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]/giu)?.length ?? 0;
  return vietnamese > letters * 0.03 ? "vi" : "en";
}

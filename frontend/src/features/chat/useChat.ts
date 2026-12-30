import { useEffect, useRef, useState } from "react";
import { chatContract } from "../../services/api";
import type { ChatReply } from "../../types/contract";
import { messageOf } from "../../utils/useRequest";

/** Backend chỉ đọc 6 lượt gần nhất. */
const MAX_HISTORY = 6;

export interface Turn {
  id: number;
  message: string;
  /** Lượt này có gửi kèm phiên bản trước không. */
  compared: boolean;
  reply?: ChatReply;
  error?: string;
}

/** Hội thoại nằm trong bộ nhớ trình duyệt; mỗi lượt gửi lại lịch sử vì server không lưu gì. */
export function useChat(file: File, previous: File | null) {
  const [turns, setTurns] = useState<Turn[]>([]);
  const known = useRef<Turn[]>([]);
  const request = useRef<AbortController | null>(null);
  const nextId = useRef(0);

  useEffect(() => () => request.current?.abort(), []);

  function update(change: (turns: Turn[]) => Turn[]) {
    known.current = change(known.current);
    setTurns(known.current);
  }

  async function send(raw: string, attached = previous) {
    const message = raw.trim();
    if (!message) return;
    request.current?.abort();
    const controller = new AbortController();
    request.current = controller;
    const id = ++nextId.current;
    const history = known.current.flatMap(({ message, reply }) => reply ? [{ message, action: reply.action, query: reply.query }] : []);
    update(turns => [...turns, { id, message, compared: attached !== null }]);
    const finish = (result: Partial<Turn>) => update(turns => turns.map(turn => turn.id === id ? { ...turn, ...result } : turn));
    try {
      finish({ reply: await chatContract(file, message, history.slice(-MAX_HISTORY), attached, controller.signal) });
    } catch (failure) {
      finish({ error: controller.signal.aborted ? "Đã dừng." : messageOf(failure) });
    }
  }

  function retry(turn: Turn) {
    update(turns => turns.filter(other => other.id !== turn.id));
    send(turn.message);
  }

  return {
    turns,
    busy: turns.some(turn => !turn.reply && !turn.error),
    send,
    retry,
    stop: () => request.current?.abort()
  };
}

export type Chat = ReturnType<typeof useChat>;

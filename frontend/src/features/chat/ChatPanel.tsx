import { useEffect, useRef, useState } from "react";
import type { RefObject } from "react";
import { useDesk } from "../../components/desk";
import { Failure } from "../../components/Failure";
import { Field } from "../../components/Field";
import { ArrowRight, Close } from "../../components/icons";
import { Waiting } from "../../components/Waiting";
import { CLAUSES } from "../../utils/clauses";
import { scrollBehavior } from "../../utils/motion";
import { Reply } from "./Reply";
import type { Chat } from "./useChat";

interface Props {
  chat: Chat;
  input: RefObject<HTMLTextAreaElement>;
  previous: File | null;
  shown: boolean;
  onPrevious: (file: File | null) => void;
}

export function ChatPanel({ chat, input, previous, shown, onPrevious }: Props) {
  const { highlight } = useDesk();
  const [text, setText] = useState("");
  const latest = useRef<HTMLLIElement>(null);
  const { turns, busy } = chat;
  const last = turns[turns.length - 1];

  // Đưa câu hỏi vừa gửi lên đầu khung, để câu trả lời dài vẫn đọc được từ dòng đầu.
  useEffect(() => {
    latest.current?.scrollIntoView({ block: "start", behavior: scrollBehavior() });
  }, [last?.id, last?.reply, last?.error]);

  // Có câu trả lời thì tô luôn trích dẫn đầu tiên, trừ khi người dùng đã sang tab khác.
  useEffect(() => {
    const passages = last?.reply?.answer?.citations ?? last?.reply?.matches ?? [];
    if (shown && passages.length) highlight(passages[0], passages);
  // Chỉ chạy khi có câu trả lời mới, không chạy lại lúc quay về tab.
  }, [last?.reply, highlight]);

  function submit() {
    if (busy || !text.trim()) {
      input.current?.focus();
      return;
    }
    chat.send(text);
    setText("");
  }

  return (
    <>
      <div className="panel-body">
        {turns.length === 0 ? (
          <div className="ask">
            <ul>
              {CLAUSES.map(({ label, question }) => question && (
                <li key={label}>
                  <button type="button" onClick={() => chat.send(question)}>
                    <span>{question}</span>
                    <ArrowRight />
                  </button>
                </li>
              ))}
            </ul>
            <p className="hint">Gửi tối đa 5 đoạn liên quan tới LLM bạn đã cấu hình.</p>
          </div>
        ) : (
          <ol className="turns" role="log" aria-label="Hội thoại">
            {turns.map(turn => (
              <li key={turn.id} ref={turn === last ? latest : undefined}>
                <p className="said">{turn.message}</p>
                {turn.reply
                  ? <Reply turn={turn} reply={turn.reply} onPrevious={file => { onPrevious(file); chat.send(turn.message, file); }} />
                  : turn.error
                    ? <Failure message={turn.error} onRetry={() => chat.retry(turn)} />
                    : <Waiting label="Đang trả lời…" slow />}
              </li>
            ))}
          </ol>
        )}
      </div>
      <div className="composer">
        {last?.reply?.routed_by === "rules" && <p className="hint">LLM chưa trả lời được, nên chức năng được chọn bằng luật.</p>}
        {previous && (
          <p className="attached">
            <span translate="no" title={previous.name}>Bản trước: {previous.name}</span>
            <button type="button" className="icon-button" aria-label="Bỏ phiên bản trước" title="Bỏ phiên bản trước" onClick={() => onPrevious(null)}><Close /></button>
          </p>
        )}
        <Field ref={input} label="Tin nhắn" placeholder="Hỏi về hợp đồng này…" action="Gửi" maxLength={500} text={text} busy={busy}
          onText={setText} onSubmit={submit} onCancel={chat.stop} />
      </div>
    </>
  );
}

import type { ChatReply } from "../../types/contract";
import { PassageList } from "../../components/PassageList";
import { PreviousPicker } from "../../components/PreviousPicker";
import { Unread } from "../../components/Unread";
import { Changes } from "../review/Changes";
import { Checklist } from "../review/Checklist";
import { Terms } from "../review/Terms";
import type { Turn } from "./useChat";

const FIRST_SHOWN = 3;
/** Hai chức năng này không đọc hợp đồng, nên trang chưa đọc được không liên quan. */
const WITHOUT_CONTRACT: ChatReply["action"][] = ["help", "decline"];

export function Reply({ turn, reply, onPrevious }: { turn: Turn; reply: ChatReply; onPrevious: (file: File) => void }) {
  const { answer } = reply;
  const answered = answer?.status === "answered";
  return (
    <div className="reply">
      {answered && <p className="reply-answer">{answer.answer}</p>}
      <p className={answered ? "hint" : undefined}>
        {reply.message}
        {answer && answer.rejected_citations > 0 && answered && ` Đã loại ${answer.rejected_citations} trích dẫn không khớp.`}
      </p>
      {answer && <PassageList passages={answer.citations} title={turn.message} firstShown={FIRST_SHOWN} />}
      {reply.matches.length > 0 && <PassageList passages={reply.matches} title={turn.message} query={reply.query} firstShown={FIRST_SHOWN} />}
      {reply.checklist.length > 0 && <Checklist items={reply.checklist} />}
      {reply.terms.length > 0 && <Terms terms={reply.terms} />}
      {reply.changes.length > 0 && <Changes changes={reply.changes} />}
      {reply.action === "compare" && !turn.compared && <PreviousPicker label="Chọn phiên bản trước" onPick={onPrevious} />}
      {!WITHOUT_CONTRACT.includes(reply.action) && <Unread pages={reply.pages_without_text} />}
      {reply.action === "compare" && <Unread pages={reply.previous_pages_without_text} previous />}
    </div>
  );
}

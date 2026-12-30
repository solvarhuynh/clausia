import type { Entry } from "../../types/contract";
import { clauseOf } from "../../utils/clauses";
import { ArrowLeft, ArrowRight } from "../../components/icons";
import { PassageList } from "../../components/PassageList";
import { Unread } from "../../components/Unread";

const EMPTY = { title: "Không thấy từ khóa này.", hint: "Thử từ khác cùng ngôn ngữ với hợp đồng." };

interface Props {
  entry: Entry;
  onBack: () => void;
  onAsk: (question: string) => void;
}

export function Results({ entry, onBack, onAsk }: Props) {
  const clause = clauseOf(entry);
  const title = clause?.label ?? entry.query;
  const passages = entry.data.matches;

  return (
    <div className="results">
      <div className="results-head">
        {/* Từ khóa tự gõ đã nằm trong ô nhập, nên không lặp lại thành tiêu đề. */}
        {clause ? (
          <button type="button" className="icon-button" onClick={onBack} aria-label="Quay lại" title="Quay lại"><ArrowLeft /></button>
        ) : (
          <button type="button" className="back" onClick={onBack}><ArrowLeft />Mọi điều khoản</button>
        )}
        <h2 className={clause ? undefined : "visually-hidden"}>{title}</h2>
      </div>
      <p className="visually-hidden" role="status">{passages.length ? `Tìm thấy ${passages.length} đoạn.` : EMPTY.title}</p>
      {passages.length === 0 && <div className="empty"><p>{EMPTY.title}</p><small>{EMPTY.hint}</small></div>}
      <PassageList passages={passages} title={title} query={entry.query} strip />
      {clause?.question && (
        <button type="button" className="follow" onClick={() => onAsk(clause.question!)}>
          <small>Hỏi trợ lý</small><span>{clause.question}</span><ArrowRight />
        </button>
      )}
      <Unread pages={entry.data.pages_without_text} />
    </div>
  );
}

import type { Entry } from "../../types/contract";
import { CLAUSES } from "../../utils/clauses";
import type { Language } from "../../utils/contract";
import { ArrowRight } from "../../components/icons";

interface Props {
  language: Language;
  asked: Entry[];
  onAsk: (question: string) => void;
}

export function Ask({ language, asked, onAsk }: Props) {
  return (
    <div className="ask">
      <ul>
        {CLAUSES.map(({ label, question }) => question && (
          <li key={label}>
            <button type="button" onClick={() => onAsk(question[language])}>
              <span>{question.vi}</span>
              {language === "en" && <small lang="en">{question.en}</small>}
              <ArrowRight />
            </button>
          </li>
        ))}
      </ul>
      <p className="hint">Gửi tối đa 5 đoạn liên quan tới LLM bạn đã cấu hình.</p>
      <History entries={asked.filter(entry => !CLAUSES.some(clause => clause.question?.[language] === entry.query))}
        onShow={entry => onAsk(entry.query)} />
    </div>
  );
}

export function History({ entries, onShow }: { entries: Entry[]; onShow: (entry: Entry) => void }) {
  if (!entries.length) return null;
  return (
    <nav className="history" aria-label="Đã tra">
      {entries.map(entry => <button type="button" key={entry.id} onClick={() => onShow(entry)}>{entry.query}</button>)}
    </nav>
  );
}

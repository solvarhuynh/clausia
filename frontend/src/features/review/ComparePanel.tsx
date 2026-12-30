import { compareContracts } from "../../services/api";
import { Failure } from "../../components/Failure";
import { PreviousPicker } from "../../components/PreviousPicker";
import { Unread } from "../../components/Unread";
import { Waiting } from "../../components/Waiting";
import { useRequest } from "../../utils/useRequest";
import { Changes } from "./Changes";

interface Props {
  file: File;
  previous: File | null;
  shown: boolean;
  onPrevious: (file: File) => void;
}

export function ComparePanel({ file, previous, shown, onPrevious }: Props) {
  const { data, error, retry } = useRequest(shown && previous !== null, previous, signal => compareContracts(file, previous!, signal));
  if (!previous) {
    return (
      <div className="compare-start">
        <h2>Bản này khác bản trước ở đâu?</h2>
        <PreviousPicker label="Chọn phiên bản trước" onPick={onPrevious} />
        <p className="hint">So từng câu, kể cả một con số.</p>
      </div>
    );
  }
  const unread = data ? data.pages_without_text.length + data.previous_pages_without_text.length : 0;
  return (
    <div className="compare">
      <div className="compare-head">
        <p><small>So với</small><span translate="no" title={previous.name}>{previous.name}</span></p>
        <PreviousPicker label="Đổi" onPick={onPrevious} />
      </div>
      {error ? <Failure message={error} onRetry={retry} />
        : !data ? <Waiting label="Đang so sánh…" />
          : data.changes.length ? <Changes changes={data.changes} />
            : <div className="empty"><p>{unread ? "Các trang đọc được có cùng câu chữ." : "Hai bản có cùng câu chữ."}</p></div>}
      {data && <Unread pages={data.pages_without_text} />}
      {data && <Unread pages={data.previous_pages_without_text} previous />}
    </div>
  );
}

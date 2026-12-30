import { reviewContract } from "../../services/api";
import { Failure } from "../../components/Failure";
import { Unread } from "../../components/Unread";
import { Waiting } from "../../components/Waiting";
import { useRequest } from "../../utils/useRequest";
import { Checklist } from "./Checklist";
import { Terms } from "./Terms";

/** `shown` hoãn việc rà soát tới lần đầu mở tab. */
export function ReviewPanel({ file, shown }: { file: File; shown: boolean }) {
  const { data, error, retry } = useRequest(shown, file, signal => reviewContract(file, signal));
  if (error) return <Failure message={error} onRetry={retry} />;
  if (!data) return <Waiting label="Đang rà soát…" />;
  return (
    <div className="review">
      <h2>Nên đọc kỹ</h2>
      <Checklist items={data.checklist} />
      <h2>Ngày và con số</h2>
      {data.terms.length ? <Terms terms={data.terms} /> : <p className="hint">Không nhận ra ngày, số tiền hay thời hạn nào.</p>}
      <Unread pages={data.pages_without_text} />
    </div>
  );
}

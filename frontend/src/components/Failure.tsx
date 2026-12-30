export function Failure({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div className="error" role="alert">
      <p>{message}</p>
      <button type="button" className="link" onClick={onRetry}>Thử lại</button>
    </div>
  );
}

import { useEffect, useRef, useState } from "react";
import { Start } from "./features/start/Start";
import { Workspace } from "./features/search/Workspace";
import { ACCEPT, checkFile } from "./utils/contract";
import { transition } from "./utils/motion";

const hasFiles = (event: DragEvent) => event.dataTransfer?.types.includes("Files") ?? false;

export default function App() {
  const [contract, setContract] = useState<{ id: number; file: File } | null>(null);
  const [error, setError] = useState("");
  const [dragging, setDragging] = useState(false);
  const picker = useRef<HTMLInputElement>(null);
  const canLeave = useRef(() => true);
  const opened = useRef(false);

  function open(file: File | undefined) {
    if (!file) return;
    const problem = checkFile(file);
    setError(problem);
    if (problem || !canLeave.current()) return;
    const change = () => setContract(current => ({ id: (current?.id ?? 0) + 1, file }));
    // Chỉ màn đầu mới trượt sang màn làm việc; đổi tệp thì tờ cũ có thể đang cuộn dở.
    if (opened.current) change();
    else transition(change);
    opened.current = true;
  }

  useEffect(() => {
    // dragenter/dragleave bắn cho từng phần tử con, nên đếm để biết khi nào rời hẳn cửa sổ.
    let depth = 0;
    const enter = (event: DragEvent) => { if (hasFiles(event)) { depth++; setDragging(true); } };
    const leave = (event: DragEvent) => { if (hasFiles(event) && --depth <= 0) { depth = 0; setDragging(false); } };
    const over = (event: DragEvent) => { if (hasFiles(event)) event.preventDefault(); };
    const drop = (event: DragEvent) => {
      if (!hasFiles(event)) return;
      event.preventDefault();
      depth = 0;
      setDragging(false);
      open(event.dataTransfer?.files[0]);
    };
    window.addEventListener("dragenter", enter);
    window.addEventListener("dragleave", leave);
    window.addEventListener("dragover", over);
    window.addEventListener("drop", drop);
    return () => {
      window.removeEventListener("dragenter", enter);
      window.removeEventListener("dragleave", leave);
      window.removeEventListener("dragover", over);
      window.removeEventListener("drop", drop);
    };
  }, []);

  const pick = () => picker.current?.click();

  return (
    <>
      <input ref={picker} type="file" accept={ACCEPT} hidden aria-label="Chọn hợp đồng"
        onChange={event => { open(event.target.files?.[0]); event.target.value = ""; }} />
      {contract
        ? <Workspace key={contract.id} file={contract.file} fileError={error} dragging={dragging} onPick={pick} canLeave={canLeave} />
        : <Start error={error} dragging={dragging} onPick={pick} onOpen={open} />}
    </>
  );
}

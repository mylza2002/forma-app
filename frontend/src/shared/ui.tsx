import { useEffect, useId, useRef, type ComponentProps } from "react";
import { ApiError } from "../api/client";
export function Button(props: ComponentProps<"button">) {
  return <button type="button" {...props} className="btn" />;
}
export function Loading() {
  return <p role="status">Cargando…</p>;
}
export function Empty({ children }: { children: string }) {
  return (
    <p role="status" className="card">
      {children}
    </p>
  );
}
export function Failure({
  error,
  retry,
}: {
  error: unknown;
  retry: () => void;
}) {
  return (
    <div role="alert" className="card">
      <p>No se pudo conectar con FORMA.</p>
      {error instanceof ApiError && error.requestId && (
        <p className="break-all">Referencia: {error.requestId}</p>
      )}
      <Button onClick={retry}>Reintentar</Button>
    </div>
  );
}
export function Confirm({
  title,
  onClose,
}: {
  title: string;
  onClose: (confirmed: boolean) => void;
}) {
  const id = useId();
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const dialog = ref.current!;
    dialog.showModal();
    return () => dialog.close();
  }, []);
  return (
    <dialog ref={ref} aria-labelledby={id} onCancel={() => onClose(false)}>
      <h2 id={id}>{title}</h2>
      <div className="flex flex-wrap gap-2">
        <Button onClick={() => onClose(false)}>Cancelar</Button>
        <Button onClick={() => onClose(true)}>Confirmar</Button>
      </div>
    </dialog>
  );
}

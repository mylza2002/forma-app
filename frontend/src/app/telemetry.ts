import type { ErrorEvent as SentryError } from "@sentry/browser";

// Rebuild the event from public constants. No exceptions, URLs or breadcrumbs.
export function sanitize(event: SentryError): SentryError {
  return {
    type: undefined,
    event_id: event.event_id,
    level: "error",
    message: "Unexpected browser error",
    platform: "javascript",
  };
}

export async function enableReporting(
  dsn: string,
  load: () => Promise<
    Pick<typeof import("@sentry/browser"), "init" | "captureEvent">
  > = () => import("@sentry/browser"),
) {
  if (
    !/^https:\/\/[a-zA-Z0-9]+@o\d+\.ingest\.(?:us\.|de\.)?sentry\.io\/\d+$/.test(
      dsn,
    )
  )
    return;
  const sdk = await load();
  sdk.init({
    dsn,
    defaultIntegrations: false,
    sendDefaultPii: false,
    sendClientReports: false,
    maxBreadcrumbs: 0,
    beforeSend: sanitize,
  });
  const report = () => {
    sdk.captureEvent({ message: "Unexpected browser error", level: "error" });
  };
  window.addEventListener("error", report);
  window.addEventListener("unhandledrejection", report);
  return () => {
    window.removeEventListener("error", report);
    window.removeEventListener("unhandledrejection", report);
  };
}

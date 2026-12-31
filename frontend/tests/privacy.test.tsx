import { it, expect, vi } from "vitest";
import { enableReporting, sanitize } from "../src/app/telemetry";
it("does not load Sentry by default or accept private credentials", async () => {
  const load = vi.fn();
  for (const dsn of [
    "",
    "https://user:private@example.invalid/1",
    "http://example.invalid",
  ])
    await enableReporting(dsn, load);
  expect(load).not.toHaveBeenCalled();
});
it("discards all free-form event fields", async () => {
  const captureEvent = vi.fn();
  const init = vi.fn();
  const stop = await enableReporting(
    "https://abc@o1.ingest.sentry.io/1",
    async () => ({ captureEvent, init }),
  );
  expect(init.mock.calls[0][0].beforeSend).toBe(sanitize);
  expect(init.mock.calls[0][0].defaultIntegrations).toBe(false);
  const event = sanitize({
    type: undefined,
    event_id: "abc",
    message: "private",
    user: { email: "private" },
    request: { url: "private" },
    extra: { password: "private" },
  });
  expect(JSON.stringify(event)).not.toContain("private");
  window.dispatchEvent(new Event("unhandledrejection"));
  expect(captureEvent).toHaveBeenCalledOnce();
  stop?.();
});

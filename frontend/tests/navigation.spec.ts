import { test, expect } from "@playwright/test";
for (const [width, scheme] of [
  [375, "dark"],
  [1280, "light"],
] as const) {
  test("Accesos y navegación " + scheme, async ({ page }) => {
    await page.setViewportSize({ width, height: 800 });
    await page.emulateMedia({ colorScheme: scheme });
    await page.goto("/");
    const response = await page.request.get("/api/v1/health/ready/");
    expect(response.status()).toBe(200);
    expect(response.headers()["cache-control"]).toContain("no-store");
    expect(response.headers()["content-security-policy"]).toContain(
      "frame-ancestors 'none'",
    );
    expect(response.headers()["access-control-allow-origin"]).toBeUndefined();
    const denied = await page.request.post("/api/v1/health/live/", {
      headers: { Origin: "https://outside.invalid" },
    });
    expect(denied.status()).toBe(403);
    expect((await denied.json()).request_id).toBe(
      denied.headers()["x-request-id"],
    );
    expect(response.headers()["x-request-id"]).toBeTruthy();
    const links = page.getByRole("navigation").getByRole("link");
    await expect(links).toHaveCount(3);
    await page.keyboard.press("Tab");
    await expect(links.first()).toBeFocused();
    for (const [i, name] of ["Panel", "Agenda", "Mi entrenamiento"].entries()) {
      await links.nth(i).click();
      await expect(page.getByRole("heading", { name })).toBeVisible();
      await expect(page.getByRole("status")).toContainText("Sin datos");
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBe(true);
      if (i !== 1) {
        const last = page.getByRole("navigation").getByRole("link").last();
        await last.focus();
        await page.keyboard.press("Enter");
        await expect(last).toHaveAttribute("aria-current", "page");
      }
      await page.getByRole("link", { name: "FORMA" }).click();
    }
  });
}
if (process.env.FORMA_WEB_URL) {
  test("Políticas de Nginx y observabilidad privada", async ({ request }) => {
    const index = await request.get("/");
    const headers = index.headers();
    expect(headers["content-security-policy"]).toContain("script-src 'self'");
    expect(headers["content-security-policy"]).not.toContain("unsafe-inline");
    expect(headers["referrer-policy"]).toBe("no-referrer");
    expect(headers["x-frame-options"]).toBe("DENY");
    expect(headers["x-content-type-options"]).toBe("nosniff");
    expect((await request.get("/metrics")).status()).toBe(404);
    expect(await (await request.get("/telemetry.txt")).text()).toBe("");
  });

  test("PWA sin respuestas API ni navegación en caché", async ({ page }) => {
    const manifest = await (
      await page.request.get("/manifest.webmanifest")
    ).json();
    expect(manifest.display).toBe("standalone");
    expect((await page.request.get(manifest.icons[0].src)).ok()).toBe(true);
    await page.goto("/panel");
    await expect(page.getByRole("heading")).toBeVisible();
    await page.evaluate(async () => {
      await navigator.serviceWorker.ready;
    });
    await page.reload();
    await page.waitForFunction(() => !!navigator.serviceWorker.controller);
    const paths = await page.evaluate(async () => {
      await fetch("/api/v1/health/live/", { credentials: "include" });
      await fetch("/api/v1/health/ready/");
      const entries = await Promise.all(
        (await caches.keys()).map(async (key) =>
          (await caches.open(key)).keys(),
        ),
      );
      return entries.flat().map((r) => new URL(r.url).pathname);
    });
    expect(paths.length).toBeGreaterThan(0);
    expect(
      paths.every(
        (path) =>
          path.startsWith("/assets/") ||
          path === "/forma.svg" ||
          path === "/manifest.webmanifest",
      ),
    ).toBe(true);
  });
}

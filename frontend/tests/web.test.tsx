import { afterEach, beforeEach, it, expect, vi } from "vitest";
import { cleanup, render, screen, fireEvent } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { App } from "../src/app/App";
import { roles, destinations } from "../src/app/routes";
import { Confirm } from "../src/shared/ui";
import { readiness } from "../src/api/client";

const id = "61b7eeac-6bcb-49b0-95a5-57397beba113";
const send = vi.fn();
function mount(path = "/") {
  history.replaceState(null, "", path);
  render(
    <QueryClientProvider client={new QueryClient()}>
      <App />
    </QueryClientProvider>,
  );
}
beforeEach(() => {
  vi.stubGlobal("fetch", send);
  send.mockImplementation(() =>
    Promise.resolve(
      Response.json({ status: "ok" }, { headers: { "X-Request-ID": id } }),
    ),
  );
});
afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
  send.mockReset();
});

it("preserva la correlación y limita la petición al origen", async () => {
  expect(await readiness()).toEqual({ data: { status: "ok" }, requestId: id });
  expect(send).toHaveBeenCalledWith(
    "/api/v1/health/ready/",
    expect.objectContaining({ cache: "no-store", credentials: "same-origin" }),
  );
});
it("rechaza respuestas inválidas y errores sin JSON", async () => {
  send
    .mockResolvedValueOnce(new Response("invalid"))
    .mockResolvedValueOnce(new Response("private", { status: 502 }));
  await expect(readiness()).rejects.toMatchObject({ code: "invalid_response" });
  await expect(readiness()).rejects.toMatchObject({
    code: "http_error",
    status: 502,
  });
});
it("ofrece reintento sin exponer el detalle del servidor", async () => {
  send.mockResolvedValueOnce(
    Response.json(
      { code: "service_unavailable", request_id: id, detail: "private" },
      { status: 503 },
    ),
  );
  mount();
  expect(screen.getByRole("status").textContent).toContain("Cargando");
  const alert = await screen.findByRole("alert");
  expect(alert.textContent).toContain(id);
  expect(alert.textContent).not.toContain("private");
  fireEvent.click(screen.getByText("Reintentar"));
  expect(await screen.findAllByRole("link")).toHaveLength(3);
});
it("recupera la navegación tras un fallo de red", async () => {
  send.mockRejectedValueOnce(new TypeError("connection"));
  mount("/panel");
  fireEvent.click(await screen.findByText("Reintentar"));
  expect(await screen.findByRole("heading")).toBeTruthy();
});
it.each(roles)("estructura de $name", async (role) => {
  mount(role.path);
  expect(await screen.findByRole("heading", { name: role.title })).toBeTruthy();
  for (const label of role.sections) {
    const link = screen.getByRole("link", { name: label });
    expect(link.getAttribute("href")).toBe(destinations[label]);
    cleanup();
    mount(destinations[label]);
    expect(
      (await screen.findByRole("link", { name: label })).getAttribute(
        "aria-current",
      ),
    ).toBe("page");
    expect(screen.getByRole("status").textContent).toContain(label);
  }
});
it("distingue cancelar, escape y confirmar", () => {
  const close = vi.fn();
  const proto = HTMLDialogElement.prototype;
  Object.defineProperty(proto, "showModal", {
    configurable: true,
    value: function (this: HTMLDialogElement) {
      this.open = true;
    },
  });
  Object.defineProperty(proto, "close", {
    configurable: true,
    value: function (this: HTMLDialogElement) {
      this.open = false;
    },
  });
  render(<Confirm title="¿Continuar?" onClose={close} />);
  const dialog = screen.getByRole("dialog", { name: "¿Continuar?" });
  fireEvent.click(screen.getByText("Cancelar"));
  fireEvent(dialog, new Event("cancel"));
  fireEvent.click(screen.getByText("Confirmar"));
  expect(close.mock.calls).toEqual([[false], [false], [true]]);
});

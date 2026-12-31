import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import "@fontsource-variable/hanken-grotesk/index.css";
import "./style.css";
import { App } from "./app/App";
import { enableReporting } from "./app/telemetry";
if (import.meta.env.PROD) {
  void fetch("/telemetry.txt", { cache: "no-store", credentials: "omit" })
    .then((response) => (response.ok ? response.text() : ""))
    .then((dsn) => enableReporting(dsn))
    .catch(() => undefined);
}
const client = new QueryClient();
createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <QueryClientProvider client={client}>
      <App />
    </QueryClientProvider>
  </StrictMode>,
);

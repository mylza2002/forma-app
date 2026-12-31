import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "tests",
  testMatch: "*.spec.ts",
  workers: 1,
  use: {
    baseURL:
      process.env.FORMA_WEB_URL ??
      process.env.FORMA_DEV_URL ??
      "http://127.0.0.1:5175",
    launchOptions: { executablePath: process.env.FORMA_CHROMIUM },
  },
});

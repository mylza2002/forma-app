import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";
import tailwind from "@tailwindcss/vite";
import { VitePWA } from "vite-plugin-pwa";
export default defineConfig({
  plugins: [
    react(),
    tailwind(),
    VitePWA({
      registerType: "autoUpdate",
      manifest: {
        name: "FORMA · Entrenamiento personalizado",
        short_name: "FORMA",
        lang: "es-CO",
        start_url: "/",
        display: "standalone",
        theme_color: "#17181c",
        background_color: "#f4f2ee",
        icons: [{ src: "/forma.svg", sizes: "any", type: "image/svg+xml" }],
      },
      workbox: {
        dontCacheBustURLsMatching: /\/assets\//,
        globPatterns: ["assets/*.{js,css,woff2}"],
        navigateFallback: null,
        runtimeCaching: [],
        cleanupOutdatedCaches: true,
      },
    }),
  ],
  server: {
    strictPort: true,
    cors: false,
    headers: {
      "X-Content-Type-Options": "nosniff",
      "Referrer-Policy": "no-referrer",
      "X-Frame-Options": "DENY",
    },
    proxy: {
      "/api/": {
        target: process.env.FORMA_PROXY_TARGET || "http://backend:8100",
        changeOrigin: false,
      },
    },
  },
  test: {
    environment: "jsdom",
    include: ["tests/*.test.tsx"],
    coverage: {
      include: ["src/**/*.{ts,tsx}"],
      exclude: ["src/**/*.d.ts", "src/main.tsx"],
      thresholds: { lines: 85, functions: 85, branches: 85, statements: 85 },
    },
  },
});

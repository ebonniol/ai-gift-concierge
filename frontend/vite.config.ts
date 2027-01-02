import { defineConfig } from "vite";
const headers = {
  "Referrer-Policy": "no-referrer",
  "Cache-Control": "no-store",
};
export default defineConfig({
  server: { headers, proxy: { "/api": "http://127.0.0.1:18080" } },
  preview: { headers },
  build: {
    rollupOptions: { input: { shop: "index.html", consult: "consult.html" } },
  },
});

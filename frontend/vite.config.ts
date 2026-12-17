import { defineConfig } from "vite";

export default defineConfig({
  server: {
    proxy: {
      "/sessions": "http://127.0.0.1:8000",
      "/articles": "http://127.0.0.1:8000",
    },
  },
});

import { defineConfig } from "vite";
import { resolve } from "path";
import vue from "@vitejs/plugin-vue";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  root: resolve("./frontend"),
  base: "/static/",
  server: {
    // Vite injects CSS into Django's document, so asset URLs need Vite's origin.
    origin: "http://localhost:5173",
  },
  plugins: [
    vue(),
    tailwindcss(),
  ],
  build: {
    outDir: resolve("./staticfiles/dist"),
    assetsDir: "",
    manifest: "manifest.json",
    emptyOutDir: true,
    rollupOptions: {
      input: resolve("./frontend/main.ts"),
    },
  },
});

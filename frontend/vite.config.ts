import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  base: "/ai-hr-platform/",
  server: {
    port: 5173,
  },
});

import path from "node:path";
import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig(({ mode }) => {
  const stackDir = path.resolve(__dirname, "..");
  const env = { ...loadEnv(mode, stackDir, ""), ...loadEnv(mode, __dirname, "") };
  const devPort = Number(env.VITE_DEV_PORT || 5173);
  const proxyTarget = (env.VITE_PROXY_API || "").trim() || "http://127.0.0.1:8000";

  return {
    plugins: [react()],
    resolve: {
      alias: {
        "@": path.resolve(__dirname, "src"),
      },
    },
    server: {
      port: Number.isFinite(devPort) && devPort > 0 ? devPort : 5173,
      proxy: {
        "/api": {
          target: proxyTarget,
          changeOrigin: true,
        },
      },
    },
  };
});

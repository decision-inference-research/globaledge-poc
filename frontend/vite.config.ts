// Standard TanStack Start + Vite config (no Lovable packages).
// Same plugins Lovable's wrapper used: tsconfig paths, TanStack Start, Nitro, React, Tailwind.
import { defineConfig } from "vite";
import { tanstackStart } from "@tanstack/react-start/plugin/vite";
import viteReact from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import tsConfigPaths from "vite-tsconfig-paths";
import { nitro } from "nitro/vite";

export default defineConfig({
  envDir: "..",
  server: { port: 3000 },
  plugins: [
    tsConfigPaths(),
    // Use src/server.ts as the server entry (SSR error wrapper).
    tanstackStart({ server: { entry: "server" } }),
    // "node-server" builds a plain Node app you can run locally with `node .output/server/index.mjs`.
    nitro({ preset: "node-server" }),
    viteReact(),
    tailwindcss(),
  ],
});

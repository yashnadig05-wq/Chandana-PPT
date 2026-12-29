// node claude-page/build.mjs  ->  claude-out/ (relative paths, no server needed)
import { build } from "esbuild";
import { cpSync, rmSync, mkdirSync } from "node:fs";
rmSync("claude-out", { recursive: true, force: true }); mkdirSync("claude-out");
await build({ entryPoints: ["claude-page/entry.tsx"], bundle: true, splitting: true, format: "esm", minify: true, outdir: "claude-out/app", jsx: "automatic",
  tsconfig: "tsconfig.json", loader: { ".woff2": "file", ".woff": "file" }, assetNames: "fonts/[name]", chunkNames: "c-[hash]", target: "es2022",
  define: { "process.env.NEXT_PUBLIC_BASE": '"."', "process.env.NODE_ENV": '"production"' } });
cpSync("claude-page/index.html", "claude-out/index.html");
cpSync("public", "claude-out", { recursive: true });

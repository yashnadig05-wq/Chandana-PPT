// node claude-page/build.mjs         ->  claude-out/ (private Claude page)
// node claude-page/build.mjs --disk  ->  claude-out/ (copy that opens by double-clicking index.html)
const disk = process.argv.includes("--disk");
const bundle = (name, rows) => { const j = "[" + rows.join(",\n") + "]"; writeFileSync(`claude-out/${name}.${disk ? "js" : "json"}`, disk ? `adaraBundle("${name}",${j});` : j); };
import { build } from "esbuild";
import { cpSync, rmSync, mkdirSync, existsSync, readFileSync, writeFileSync } from "node:fs";
rmSync("claude-out", { recursive: true, force: true }); mkdirSync("claude-out");
// film frames travel as a few bundles, coarse pass first
const packs = {}; mkdirSync("claude-out/film");
for (const [set, step] of [["land", 2], ["port", 3]]) {
  const count = Math.ceil(340 / step) + 1, order = new Set(), out = [[]];
  for (const s of [16, 8, 4, 2, 1]) for (let i = 0; i < count; i += s) order.add(i);
  let size = 0;
  for (const i of order) {
    const f = `public/film/${set}/${String(Math.min(i * step, 340)).padStart(4, "0")}.webp`;
    if (!existsSync(f)) continue;
    const b = readFileSync(f).toString("base64");
    if (size + b.length > 1.6e6) { out.push([]); size = 0; }
    out.at(-1).push([i, b]); size += b.length;
  }
  out.forEach((p, k) => bundle(`film/${set}-${k}`, p.map((x) => JSON.stringify(x))));
  packs[set] = out.length;
}
await build({ entryPoints: ["claude-page/entry.tsx"], bundle: true, format: disk ? "iife" : "esm", minify: true, splitting: false, outdir: "claude-out/app", jsx: "automatic",
  tsconfig: "tsconfig.json", loader: { ".woff2": "file", ".woff": "file" }, assetNames: "fonts/[name]", chunkNames: "[name]", target: "es2022",
  define: { "process.env.NEXT_PUBLIC_BASE": '"."', "process.env.NEXT_PUBLIC_PACKS": JSON.stringify(JSON.stringify(packs)), "process.env.NEXT_PUBLIC_FROM_DISK": disk ? '"1"' : '"0"', "process.env.NODE_ENV": '"production"' } });
writeFileSync("claude-out/index.html", readFileSync("claude-page/index.html", "utf8").replace('<script type="module"', disk ? "<script" : '<script type="module"'));
mkdirSync("claude-out/products");
for (const id of ["vivaah", "saptapadi", "karya", "sabha", "naam", "deepa", "parivaar", "vanya"]) {
  const file = (k) => `public/products/${id}-${String(k).padStart(2, "0")}.webp`;
  cpSync(file(0), `claude-out/products/${id}-00.webp`);
  bundle(`products/${id}`, Array.from({ length: 16 }, (_, k) => JSON.stringify(readFileSync(file(k)).toString("base64"))));
}
for (const d of ["people", "stills"]) if (existsSync(`public/${d}`)) cpSync(`public/${d}`, `claude-out/${d}`, { recursive: true });
for (const f of ["land/0000", "land/0180", "land/0262", "land/0312", "port/0000"]) if (existsSync(`public/film/${f}.webp`)) cpSync(`public/film/${f}.webp`, `claude-out/film/${f}.webp`);
console.log("packs", packs);

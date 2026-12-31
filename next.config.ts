import type { NextConfig } from "next";

// Static export: `out/` can be hosted anywhere. Set NEXT_PUBLIC_BASE=/repo-name for a sub-path host.
const base = process.env.NEXT_PUBLIC_BASE || "";
const config: NextConfig = { output: "export", basePath: base || undefined, images: { unoptimized: true } };
export default config;

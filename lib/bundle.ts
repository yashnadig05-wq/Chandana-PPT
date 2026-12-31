import { asset } from "./asset";
/**
 * Loads a data bundle. The downloadable copy is opened straight from disk, where browsers block fetch(),
 * so there each bundle is a small script that hands its data to window.adaraBundle.
 */
const FROM_DISK = process.env.NEXT_PUBLIC_FROM_DISK === "1";
type W = Window & { adaraBundle?: (name: string, data: unknown) => void };
const waiting = new Map<string, (data: unknown) => void>();
export async function loadBundle<T>(name: string, signal: AbortSignal): Promise<T> {
  if (!FROM_DISK) {
    const r = await fetch(asset(`/${name}.json`), { signal });
    if (!r.ok) throw new Error(String(r.status));
    return r.json() as Promise<T>;
  }
  (window as W).adaraBundle ??= (n, data) => { waiting.get(n)?.(data); waiting.delete(n); };
  return new Promise<T>((resolve, reject) => {
    const s = document.createElement("script");
    waiting.set(name, resolve as (data: unknown) => void);
    s.src = asset(`/${name}.js`); s.onload = () => s.remove(); s.onerror = () => { s.remove(); reject(new Error(name)); };
    document.head.append(s);
  });
}

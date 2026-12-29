/**
 * Streams a rendered frame sequence and keeps only a small decoded window in memory.
 * Compressed blobs are cheap (~50 KB each); decoded bitmaps are ~3.7 MB each, so at most
 * WINDOW of them exist at once and every evicted bitmap is closed.
 */
import { asset } from "@/lib/asset";
export type SetName = "land" | "port";
export type FilmSet = { step: number; last: number };
export const SETS: Record<SetName, FilmSet> = { land: { step: 2, last: 340 }, port: { step: 3, last: 340 } };
/** Set only in the private Claude page build: how many bundles of frames each cut was packed into. */
const PACKS: Partial<Record<SetName, number>> = JSON.parse(process.env.NEXT_PUBLIC_PACKS || "{}");
const BACK = 7, AHEAD = 9;

export class FrameStream {
  readonly count: number;
  private blobs: (Blob | null)[];
  private bitmaps = new Map<number, ImageBitmap>();
  private decoding = new Set<number>();
  private queue: number[];
  private abort = new AbortController();
  private centre = 0;
  private dead = false;
  /** frames fetched or given up on, for the progress line */
  settled = 0;

  constructor(readonly name: SetName, private onChange: () => void) {
    const { step, last } = SETS[name];
    this.count = Math.ceil(last / step) + 1;
    this.blobs = Array(this.count).fill(null);
    // coarse pass first: the whole story is scrubbable early, then it sharpens in time
    const seen = new Set<number>();
    this.queue = [];
    for (const s of [16, 8, 4, 2, 1]) for (let i = 0; i < this.count; i += s) if (!seen.has(i)) { seen.add(i); this.queue.push(i); }
    const packs = PACKS[name];
    if (packs) void this.unpack(packs); else for (let i = 0; i < 6; i++) void this.pump();
  }
  /** film-time (0..340) to a fractional index in this set */
  index(t: number) {
    const { step, last } = SETS[this.name], n = this.count - 1, lastStep = (n - 1) * step;
    return t <= lastStep ? t / step : n - 1 + (t - lastStep) / (last - lastStep);
  }
  private url(i: number) {
    const { step, last } = SETS[this.name];
    return asset(`/film/${this.name}/${String(Math.min(i * step, last)).padStart(4, "0")}.webp`);
  }
  /** Bundles are packed coarse-first too, so the first one already spans the whole film. */
  private async unpack(n: number) {
    for (let k = 0; k < n && !this.dead; k++) for (let tries = 0; tries < 3 && !this.dead; tries++) {
      try {
        const r = await fetch(asset(`/film/${this.name}-${k}.json`), { signal: this.abort.signal });
        if (!r.ok) throw new Error(String(r.status));
        for (const [i, b64] of (await r.json()) as [number, string][]) {
          this.blobs[i] = new Blob([Uint8Array.from(atob(b64), (c) => c.charCodeAt(0))], { type: "image/webp" });
        }
        this.settled = Math.round(((k + 1) / n) * this.count); this.seek(this.centre);
        break;
      } catch { if (!this.dead) await new Promise((s) => setTimeout(s, 700 * (tries + 1))); }
    }
  }
  private async pump() {
    while (!this.dead && this.queue.length) {
      // of the next few in the plan, take whichever is closest to where the visitor is
      let best = 0;
      for (let k = 1; k < Math.min(12, this.queue.length); k++)
        if (Math.abs(this.queue[k] - this.centre) < Math.abs(this.queue[best] - this.centre)) best = k;
      const i = this.queue.splice(best, 1)[0];
      for (let tries = 0; tries < 3 && !this.dead; tries++) {
        try {
          const r = await fetch(this.url(i), { signal: this.abort.signal });
          if (r.status === 404) break; // not in this build: its neighbour is shown
          if (!r.ok) throw new Error(String(r.status));
          this.blobs[i] = await r.blob();
          if (Math.abs(i - this.centre) <= AHEAD || this.bitmaps.size === 0) this.seek(this.centre);
          break;
        } catch { if (this.dead) return; await new Promise((s) => setTimeout(s, 500 * (tries + 1))); }
      }
      this.settled++;
    }
  }
  seek(i: number, dir = 1) {
    this.centre = Math.max(0, Math.min(this.count - 1, Math.round(i)));
    const lo = this.centre - (dir > 0 ? BACK : AHEAD), hi = this.centre + (dir > 0 ? AHEAD : BACK);
    const want = [this.nearestBlob(this.centre)];
    for (let d = 1; d <= AHEAD; d++) { if (this.centre + d <= hi) want.push(this.centre + d); if (this.centre - d >= lo) want.push(this.centre - d); }
    for (const w of want) if (w >= 0 && w < this.count) void this.decode(w);
    const keep = this.nearest(this.centre);
    for (const [k, b] of this.bitmaps) if ((k < lo - 2 || k > hi + 2) && k !== keep) { b.close(); this.bitmaps.delete(k); }
  }
  private async decode(i: number) {
    const blob = this.blobs[i];
    if (!blob || this.bitmaps.has(i) || this.decoding.has(i)) return;
    this.decoding.add(i);
    try {
      const b = await createImageBitmap(blob);
      if (this.dead) b.close(); else { this.bitmaps.set(i, b); this.onChange(); }
    } catch { /* a corrupt frame is skipped; its neighbour is shown */ } finally { this.decoding.delete(i); }
  }
  private nearestBlob(i: number) {
    for (let d = 0; d < this.count; d++) { if (this.blobs[i - d]) return i - d; if (this.blobs[i + d]) return i + d; }
    return -1;
  }
  nearest(i: number) {
    let best = -1, bd = Infinity;
    for (const k of this.bitmaps.keys()) { const d = Math.abs(k - i); if (d < bd) { bd = d; best = k; } }
    return best;
  }
  get(i: number) { return this.bitmaps.get(i); }
  get decoded() { return this.bitmaps.size; }
  destroy() {
    this.dead = true; this.abort.abort();
    for (const b of this.bitmaps.values()) b.close();
    this.bitmaps.clear(); this.blobs = []; this.queue = [];
  }
}

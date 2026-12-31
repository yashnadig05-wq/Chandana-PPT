"use client";
import { useEffect, useRef, useState } from "react";
import { asset } from "@/lib/asset";
import { loadBundle } from "@/lib/bundle";
import { TURN } from "@/lib/products";
const src = (id: string, i: number) => asset(`/products/${id}-${String(i).padStart(2, "0")}.webp`);

/** The private Claude page ships each turntable as one bundle instead of sixteen files. */
const PACKED = process.env.NEXT_PUBLIC_PACKS ? true : false;

/**
 * A rendered 360° presentation. `drag`: the viewer turns it by hand (or with arrow keys).
 * Otherwise the box leans toward the pointer. Frames load only once someone shows interest.
 */
export default function Turntable({ id, alt, drag = false, eager = false }: { id: string; alt: string; drag?: boolean; eager?: boolean }) {
  const [i, setI] = useState(0), [armed, setArmed] = useState(drag);
  const imgs = useRef<HTMLImageElement[]>([]), hold = useRef<{ x: number; i: number } | null>(null);
  useEffect(() => {
    if (!armed) return;
    const load = (u: string) => { const m = new Image(); m.src = u; return m; };
    if (!PACKED) { imgs.current = Array.from({ length: TURN }, (_, k) => load(src(id, k))); return () => { imgs.current = []; }; }
    const stop = new AbortController(), urls: string[] = [];
    loadBundle<string[]>(`products/${id}`, stop.signal).then((list) => {
      if (stop.signal.aborted) return;
      imgs.current = list.map((b) => { const u = URL.createObjectURL(new Blob([Uint8Array.from(atob(b), (c) => c.charCodeAt(0))], { type: "image/webp" })); urls.push(u); return load(u); });
    }).catch(() => { /* the front view stays */ });
    return () => { stop.abort(); imgs.current = []; urls.forEach((u) => URL.revokeObjectURL(u)); };
  }, [armed, id]);
  const show = (k: number) => { const n = ((Math.round(k) % TURN) + TURN) % TURN; if (imgs.current[n]?.naturalWidth) setI(n); };
  return (
    <div className={`turn${drag ? " drag" : ""}`}
      {...(drag ? { tabIndex: 0, role: "slider", "aria-label": `Turn ${alt}`, "aria-valuemin": 0, "aria-valuemax": 359, "aria-valuenow": Math.round((i / TURN) * 360) } : {})}
      onPointerEnter={() => setArmed(true)}
      onPointerDown={(e) => { if (drag) { hold.current = { x: e.clientX, i }; e.currentTarget.setPointerCapture(e.pointerId); } }}
      onPointerMove={(e) => {
        const r = e.currentTarget.getBoundingClientRect();
        if (drag) { if (hold.current) show(hold.current.i + ((e.clientX - hold.current.x) / r.width) * TURN); }
        else if (e.pointerType === "mouse") show(((e.clientX - r.left) / r.width - 0.5) * 6);
      }}
      onPointerUp={() => { hold.current = null; }} onPointerCancel={() => { hold.current = null; }}
      onPointerLeave={() => { if (!drag) setI(0); }}
      onKeyDown={(e) => { if (drag && (e.key === "ArrowLeft" || e.key === "ArrowRight")) { e.preventDefault(); show(i + (e.key === "ArrowRight" ? 1 : -1)); } }}>
      <img src={i && PACKED ? imgs.current[i]?.src ?? src(id, 0) : src(id, i)} alt={alt} width={600} height={750} loading={eager ? "eager" : "lazy"} draggable={false} />
    </div>
  );
}

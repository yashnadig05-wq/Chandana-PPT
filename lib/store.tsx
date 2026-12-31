"use client";
import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { byId } from "./products";

export type Line = { key: string; id: string; qty: number; note: string };
type Panel = { type: "product"; id: string; note?: string } | { type: "bag" } | null;
type Store = {
  lines: Line[]; count: number; total: number; panel: Panel;
  add: (id: string, qty: number, note: string) => void;
  setQty: (key: string, qty: number) => void;
  clear: () => void;
  openProduct: (id: string, note?: string) => void; openBag: () => void; close: () => void;
};
const Ctx = createContext<Store | null>(null);
const KEY = "adara-bag";

export function StoreProvider({ children }: { children: ReactNode }) {
  const [lines, setLines] = useState<Line[]>([]);
  const [ready, setReady] = useState(false);
  const [panel, setPanel] = useState<Panel>(null);

  useEffect(() => {
    try {
      const raw: unknown = JSON.parse(localStorage.getItem(KEY) || "[]");
      if (Array.isArray(raw)) setLines(raw.filter((l) => l && byId(l.id) && l.qty > 0 && typeof l.key === "string"));
    } catch { /* storage blocked or corrupt: start with an empty bag */ }
    setReady(true);
  }, []);
  useEffect(() => {
    if (!ready) return;
    try { localStorage.setItem(KEY, JSON.stringify(lines)); } catch { /* private mode */ }
  }, [lines, ready]);

  const add = useCallback((id: string, qty: number, note: string) => {
    const key = `${id}|${note.trim()}`;
    setLines((ls) => ls.some((l) => l.key === key)
      ? ls.map((l) => (l.key === key ? { ...l, qty: Math.min(99, l.qty + qty) } : l))
      : [...ls, { key, id, qty, note: note.trim() }]);
    setPanel({ type: "bag" });
  }, []);
  const setQty = useCallback((key: string, qty: number) =>
    setLines((ls) => (qty < 1 ? ls.filter((l) => l.key !== key) : ls.map((l) => (l.key === key ? { ...l, qty: Math.min(99, qty) } : l)))), []);
  const clear = useCallback(() => setLines([]), []);
  const openProduct = useCallback((id: string, note?: string) => setPanel({ type: "product", id, note }), []);
  const openBag = useCallback(() => setPanel({ type: "bag" }), []);
  const close = useCallback(() => setPanel(null), []);

  const value = useMemo<Store>(() => ({
    lines, panel, add, setQty, clear, openProduct, openBag, close,
    count: lines.reduce((n, l) => n + l.qty, 0),
    total: lines.reduce((n, l) => n + l.qty * (byId(l.id)?.price ?? 0), 0),
  }), [lines, panel, add, setQty, clear, openProduct, openBag, close]);
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}
export const useStore = () => {
  const s = useContext(Ctx);
  if (!s) throw new Error("useStore must be used inside StoreProvider");
  return s;
};

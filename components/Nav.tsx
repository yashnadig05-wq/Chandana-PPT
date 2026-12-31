"use client";
import { useEffect, useState } from "react";
import { Emblem, Wordmark } from "./Logo";
import { useStore } from "@/lib/store";
const LINKS = [["Collections", "#collections"], ["Weddings", "#weddings"], ["Corporate", "#corporate"], ["Our Story", "#story"], ["Contact", "#contact"]];

export default function Nav() {
  const { count, openBag } = useStore();
  const [solid, setSolid] = useState(false), [open, setOpen] = useState(false);
  useEffect(() => {
    const film = document.querySelector(".film");
    if (!film) return;
    const io = new IntersectionObserver(([e]) => setSolid(!e.isIntersecting), { rootMargin: "0px 0px -95% 0px" });
    io.observe(film); return () => io.disconnect();
  }, []);
  useEffect(() => {
    if (!open) return;
    const k = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    addEventListener("keydown", k); return () => removeEventListener("keydown", k);
  }, [open]);
  return (
    <header className={`nav${solid ? " solid" : ""}${open ? " open" : ""}`}>
      <a className="nav-logo" href="#top" aria-label="ADARA, back to the beginning" onClick={() => setOpen(false)}><Emblem /><Wordmark /></a>
      <nav id="menu" aria-label="Main">{LINKS.map(([t, h]) => <a key={h} href={h} onClick={() => setOpen(false)}>{t}</a>)}</nav>
      <button className="nav-bag" onClick={() => { setOpen(false); openBag(); }} aria-label={`Shopping bag, ${count} ${count === 1 ? "item" : "items"}`}>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 8h14l1 13H4L5 8Zm4 3V6.5a3 3 0 0 1 6 0V11" /></svg>{count > 0 && <b>{count}</b>}
      </button>
      <button className="nav-menu" aria-expanded={open} aria-controls="menu" onClick={() => setOpen(!open)}>{open ? "Close" : "Menu"}</button>
    </header>
  );
}

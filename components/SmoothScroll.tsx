"use client";
import { useEffect } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import Lenis from "lenis";
import { useStore } from "@/lib/store";
gsap.registerPlugin(ScrollTrigger);
let lenis: Lenis | null = null;

/** One clock for everything: Lenis is driven by GSAP's ticker. Touch keeps native momentum. */
export default function SmoothScroll() {
  const { panel } = useStore();
  useEffect(() => {
    const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const l = reduce ? null : new Lenis({ lerp: 0.11 });
    lenis = l;
    const raf = (t: number) => l?.raf(t * 1000);
    l?.on("scroll", ScrollTrigger.update);
    gsap.ticker.add(raf); gsap.ticker.lagSmoothing(0);
    const go = (e: MouseEvent) => {
      const a = (e.target as Element).closest?.<HTMLAnchorElement>('a[href^="#"]');
      if (!a || e.metaKey || e.ctrlKey) return;
      const id = a.getAttribute("href")!, t = document.querySelector<HTMLElement>(id);
      if (!t) return;
      e.preventDefault(); history.replaceState(null, "", id);
      // long jumps cut straight there, so nobody has to sit through the film again
      const far = Math.abs(t.getBoundingClientRect().top) > innerHeight * 2.5;
      if (l) { l.start(); l.scrollTo(id === "#top" ? 0 : t, { immediate: far, force: true }); } else t.scrollIntoView();
      t.setAttribute("tabindex", "-1"); t.focus({ preventScroll: true });
    };
    document.addEventListener("click", go);
    return () => { document.removeEventListener("click", go); gsap.ticker.remove(raf); l?.destroy(); lenis = null; };
  }, []);
  useEffect(() => { if (panel) lenis?.stop(); else lenis?.start(); }, [panel]);
  return null;
}

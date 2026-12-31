"use client";
import { Component, Suspense, lazy, useEffect, useRef, useState, type ReactNode } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { Emblem, Wordmark } from "../Logo";
gsap.registerPlugin(ScrollTrigger);
const Emblem3D = lazy(() => import("./Emblem3D"));

/** If WebGL is missing or fails, the flat emblem simply stays. */
class Guard extends Component<{ children: ReactNode; fallback: ReactNode }, { bad: boolean }> {
  state = { bad: false };
  static getDerivedStateFromError() { return { bad: true }; }
  render() { return this.state.bad ? this.props.fallback : this.props.children; }
}
export default function Finale() {
  const root = useRef<HTMLElement>(null), progress = useRef(0);
  const [near, setNear] = useState(false), [active, setActive] = useState(false);
  useEffect(() => {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return; // the still emblem is the reduced-motion version
    const el = root.current!;
    let gl = false;
    try { const c = document.createElement("canvas").getContext("webgl2"); gl = !!c; c?.getExtension("WEBGL_lose_context")?.loseContext(); } catch { gl = false; }
    if (!gl) return;
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) setNear(true); setActive(e.isIntersecting); }, { rootMargin: "30%" }); io.observe(el);
    const st = ScrollTrigger.create({ trigger: el, start: "top bottom", end: "center center", onUpdate: (s) => { progress.current = s.progress; } });
    progress.current = st.progress;
    return () => { io.disconnect(); st.kill(); };
  }, []);
  const flat = <Emblem className="finale-flat" />;
  return (
    <section className="finale" ref={root} aria-label="ADARA">
      <div className="finale-3d">{near ? <Guard fallback={flat}><Suspense fallback={flat}><Emblem3D progress={progress} active={active} /></Suspense></Guard> : flat}</div>
      <Wordmark className="finale-word" />
      <p>Every Gift Carries a Story.</p>
      <a className="btn" href="#collections">Choose a gift</a>
    </section>
  );
}

"use client";
import { useEffect, useRef, useState } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { FrameStream, type SetName } from "./frames";
import { asset } from "@/lib/asset";

gsap.registerPlugin(ScrollTrigger);

/** One take: [film frame, share of the scroll spent reaching it]. */
const PACE: [number, number][] = [[60, 1.5], [104, 1.3], [160, 1.5], [200, 1.1], [250, 1.9], [272, 0.9], [314, 1.5], [340, 1.2]];
/** Captions live on film time, so they stay locked to the picture in both directions. */
const LINES = [
  { from: 128, to: 160, text: "Someone here is about to be remembered." },
  { from: 176, to: 206, text: "It begins with an ordinary box." },
  { from: 252, to: 274, text: "Then it is made theirs." },
  { from: 292, to: 316, text: "For weddings, for work, for no reason at all." },
];
const STILLS = [[0, "The ADARA emblem in a carved Jamun hall"], [180, "A wedding pavilion; a gift passes between two people"], [262, "The finished ADARA box on a brass tray"], [312, "ADARA boxes among family, friends and colleagues"]] as const;

export default function Film() {
  const root = useRef<HTMLElement>(null), canvas = useRef<HTMLCanvasElement>(null);
  const [pct, setPct] = useState(0);

  useEffect(() => {
    const el = root.current!, cv = canvas.current!, ctx = cv.getContext("2d", { alpha: false })!;
    const mm = gsap.matchMedia();
    mm.add("(prefers-reduced-motion: no-preference)", () => {
      const film = { t: 0 };
      let stream: FrameStream | null = null, shown = 0, dir = 1, dirty = true, visible = true, lastPct = -1;
      const setFor = (): SetName => (cv.clientWidth / cv.clientHeight < 0.85 ? "port" : "land");
      const mount = () => {
        const name = setFor();
        if (stream?.name === name) return;
        stream?.destroy();
        stream = new FrameStream(name, () => { dirty = true; });
        shown = stream.index(film.t); stream.seek(shown);
      };
      const size = () => {
        const d = Math.min(devicePixelRatio || 1, 1.5);
        const w = Math.round(cv.clientWidth * d), h = Math.round(cv.clientHeight * d);
        if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; dirty = true; }
        mount();
      };
      const paint = (b: ImageBitmap, a: number) => {
        const s = Math.max(cv.width / b.width, cv.height / b.height), w = b.width * s, h = b.height * s;
        ctx.globalAlpha = a; ctx.drawImage(b, (cv.width - w) / 2, (cv.height - h) / 2, w, h);
      };
      const tick = () => {
        if (!stream || !visible) return;
        // glide to a whole frame: neighbours blend only while moving, and rest is always crisp
        const goal = Math.round(stream.index(film.t)), gap = goal - shown;
        if (Math.abs(gap) > 0.02) { dir = Math.sign(gap); shown += gap * 0.32; dirty = true; } else if (shown !== goal) { shown = goal; dirty = true; }
        const p = Math.round((stream.loaded / stream.count) * 100);
        if (p !== lastPct) { lastPct = p; setPct(p); }
        if (!dirty) return;
        dirty = false; stream.seek(shown, dir);
        const i = Math.floor(shown), a = stream.get(i), b = stream.get(i + 1), f = shown - i;
        if (a) { paint(a, 1); if (b && f > 0.02) paint(b, f); }
        else { const n = stream.get(stream.nearest(shown)); if (!n) return; paint(n, 1); }
        if (!cv.dataset.on) cv.dataset.on = "1";
        cv.dataset.frame = String(Math.round(shown));
      };
      size();
      const ro = new ResizeObserver(size); ro.observe(cv);
      const io = new IntersectionObserver(([e]) => { visible = e.isIntersecting; }, { rootMargin: "20%" }); io.observe(el);
      gsap.ticker.add(tick);

      const tl = gsap.timeline({ defaults: { ease: "none" }, scrollTrigger: { trigger: el, start: "top top", end: "bottom bottom", scrub: 0.5, invalidateOnRefresh: true } });
      let at = 0, prev = 0;
      const time = (f: number) => { let a = 0, p = 0; for (const [q, d] of PACE) { if (f <= q) return a + ((f - p) / (q - p)) * d; a += d; p = q; } return a; };
      for (const [f, d] of PACE) { tl.to(film, { t: f, duration: d }, at); at += d; prev = f; }
      void prev;
      tl.to(".film-hint", { autoAlpha: 0, duration: 0.3 }, 0.1);
      gsap.utils.toArray<HTMLElement>(".film-line", el).forEach((n, i) => {
        const a = time(LINES[i].from), b = time(LINES[i].to);
        tl.fromTo(n, { autoAlpha: 0, y: 26 }, { autoAlpha: 1, y: 0, duration: 0.24 }, a).to(n, { autoAlpha: 0, y: -18, duration: 0.2 }, b - 0.2);
      });
      tl.fromTo(".film-wash", { opacity: 0 }, { opacity: 1, duration: 0.42 }, at - 0.42); // liquid settles into the site's own ground
      return () => { gsap.ticker.remove(tick); ro.disconnect(); io.disconnect(); stream?.destroy(); stream = null; delete cv.dataset.on; };
    }, el);
    return () => mm.revert();
  }, []);

  return (
    <section ref={root} className="film" id="top" aria-label="The ADARA film">
      <h1 className="sr">ADARA. Every gift carries a story.</h1>
      <div className="film-stage">
        <picture>
          <source media="(max-aspect-ratio: 85/100)" srcSet={asset("/film/port/0000.webp")} />
          <img className="film-poster" src={asset("/film/land/0000.webp")} alt="The ADARA emblem, in three dimensions, in a carved Jamun hall lit by brass lamps" fetchPriority="high" />
        </picture>
        <canvas ref={canvas} aria-hidden="true" />
        <div className="film-shade" />
        {LINES.map((l) => <p key={l.text} className="film-line">{l.text}</p>)}
        <div className="film-hint"><span>Scroll to begin</span><i /></div>
        <a className="film-skip" href="#collections">Go to the gifts</a>
        <div className="film-wash" />
        <div className="film-load" style={{ transform: `scaleX(${pct / 100})`, opacity: pct >= 100 ? 0 : 1 }} role="progressbar" aria-label="Loading film" aria-valuenow={pct} />
      </div>
      <div className="film-stills">
        {STILLS.map(([f, alt]) => <img key={f} src={asset(`/film/land/${String(f).padStart(4, "0")}.webp`)} alt={alt} loading={f ? "lazy" : "eager"} />)}
      </div>
    </section>
  );
}

"use client";
import { useEffect, useRef, useState } from "react";
import { asset } from "@/lib/asset";
import { useStore } from "@/lib/store";

/** Where the rendered ivory card sits in personal.webp (fractions; TL, TR, BR, BL). */
const CARD = [[0.3475, 0.4721], [0.6186, 0.4217], [0.6614, 0.625], [0.3699, 0.6835]];
const W = 480, H = 320;
const IMG = [1600, 1200];
/** Projective transform taking a W×H rectangle onto the card, so type lies on the paper. */
function project(bw: number, bh: number) {
  const s = Math.max(bw / IMG[0], bh / IMG[1]), w = IMG[0] * s, h = IMG[1] * s, ox = (bw - w) / 2, oy = (bh - h) / 2; // matches object-fit: cover
  const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = CARD.map(([x, y]) => [ox + x * w, oy + y * h]);
  const dx1 = x1 - x2, dx2 = x3 - x2, sx = x0 - x1 + x2 - x3, dy1 = y1 - y2, dy2 = y3 - y2, sy = y0 - y1 + y2 - y3;
  const den = dx1 * dy2 - dx2 * dy1, g = (sx * dy2 - dx2 * sy) / den, k = (dx1 * sy - sx * dy1) / den;
  const m = [(x1 - x0 + g * x1) / W, (y1 - y0 + g * y1) / W, 0, g / W, (x3 - x0 + k * x3) / H, (y3 - y0 + k * y3) / H, 0, k / H, 0, 0, 1, 0, x0, y0, 0, 1];
  return `matrix3d(${m.map((v) => +v.toFixed(8)).join(",")})`;
}
export default function Personalise() {
  const { openProduct } = useStore();
  const box = useRef<HTMLDivElement>(null);
  const [m, setM] = useState(""), [name, setName] = useState("Meera aunty"), [line, setLine] = useState("thank you for coming.");
  useEffect(() => {
    const el = box.current!, ro = new ResizeObserver(() => setM(project(el.clientWidth, el.clientHeight)));
    ro.observe(el); return () => ro.disconnect();
  }, []);
  return (
    <section className="personal" id="personalised">
      <div className="personal-pic" ref={box}>
        <img src={asset("/stills/personal.webp")} alt="An open ADARA box with an ivory card resting on tissue" width={1600} height={1200} loading="lazy" />
        <p className="on-card" style={{ transform: m, visibility: m ? "visible" : "hidden" }} aria-live="polite"><span>{name && `${name},`}</span><span>{line}</span></p>
      </div>
      <div className="personal-text">
        <h2>Say it in your own words</h2>
        <p>Every box can carry a name, a note and a choice of what goes inside. Write the card here and see it on the paper.</p>
        <label htmlFor="who">Who is it for?</label>
        <input id="who" value={name} maxLength={22} onChange={(e) => setName(e.target.value)} autoComplete="off" />
        <label htmlFor="words">What would you like to say?</label>
        <input id="words" value={line} maxLength={34} onChange={(e) => setLine(e.target.value)} autoComplete="off" />
        <button className="btn dark" onClick={() => openProduct("naam", [name && `${name},`, line].filter(Boolean).join(" "))}>Put this card in a box</button>
        <p>We can also print names on the sleeve, match a wedding palette or build a box around one person. <a href="#contact">Tell us about them.</a></p>
      </div>
    </section>
  );
}

"use client";
import { useEffect, useRef, useState } from "react";
import { useStore } from "@/lib/store";
import { byId, type Product } from "@/lib/products";
import { asset, inr } from "@/lib/asset";
import Turntable from "./Turntable";

const Qty = ({ n, set, label }: { n: number; set: (n: number) => void; label: string }) => (
  <div className="qty" role="group" aria-label={`Quantity of ${label}`}>
    <button onClick={() => set(n - 1)} aria-label="One fewer">−</button><output>{n}</output><button onClick={() => set(n + 1)} aria-label="One more">+</button>
  </div>
);

function Detail({ p, note: initial }: { p: Product; note?: string }) {
  const { add } = useStore();
  const [qty, setQty] = useState(1), [note, setNote] = useState(initial ?? "");
  return (
    <div className="detail">
      <div className="detail-view"><Turntable id={p.id} alt={`${p.name} gift box`} drag eager /><p>Drag to turn</p></div>
      <div className="detail-text">
        <h2 id="panel-title">{p.name}</h2>
        <p className="price">{inr(p.price)}</p>
        <p>{p.about}</p>
        <h3>Inside the box</h3>
        <ul>{p.inside.map((x) => <li key={x}>{x}</li>)}</ul>
        <label htmlFor="note">Words for the card <span>(optional)</span></label>
        <textarea id="note" rows={2} maxLength={120} value={note} onChange={(e) => setNote(e.target.value)} placeholder="Meera aunty, thank you for coming." />
        <div className="buy"><Qty n={qty} set={(n) => setQty(Math.max(1, Math.min(99, n)))} label={p.name} /><button className="btn" onClick={() => add(p.id, qty, note)}>Add to bag, {inr(p.price * qty)}</button></div>
        <p className="fine">Demonstration piece. Contents and price are illustrative.</p>
      </div>
    </div>
  );
}
function Bag() {
  const { lines, total, setQty, clear, close, openProduct } = useStore();
  const [done, setDone] = useState(false);
  if (done) return <div className="bag"><h2 id="panel-title">Order complete</h2><p>This is a demonstration shop, so nothing was charged and nothing will ship. On the live store, this is where delivery and payment begin.</p><button className="btn" onClick={close}>Back to the gifts</button></div>;
  if (!lines.length) return <div className="bag"><h2 id="panel-title">Your bag</h2><p>Nothing here yet. Choose a box and it will wait for you, even if you leave and come back.</p><a className="btn" href="#collections" onClick={close}>Explore the collections</a></div>;
  return (
    <div className="bag">
      <h2 id="panel-title">Your bag</h2>
      <ul className="lines">{lines.map((l) => { const p = byId(l.id)!; return (
        <li key={l.key}>
          <button className="thumb" onClick={() => openProduct(p.id, l.note)} aria-label={`View ${p.name}`}><img src={asset(`/products/${p.id}-00.webp`)} alt="" width={600} height={750} /></button>
          <div><strong>{p.name}</strong>{l.note && <em>“{l.note}”</em>}<div className="line-row"><Qty n={l.qty} set={(n) => setQty(l.key, n)} label={p.name} /><button className="text" onClick={() => setQty(l.key, 0)}>Remove</button></div></div>
          <span>{inr(p.price * l.qty)}</span>
        </li>); })}</ul>
      <div className="total"><span>Total</span><strong>{inr(total)}</strong></div>
      <button className="btn" onClick={() => { clear(); setDone(true); }}>Place demonstration order</button>
      <p className="fine">No payment is taken on this site.</p>
    </div>
  );
}
export default function Panels() {
  const { panel, close } = useStore();
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => { const d = ref.current!; if (panel && !d.open) d.showModal(); if (!panel && d.open) d.close(); if (panel) d.scrollTop = 0; }, [panel]);
  const p = panel?.type === "product" ? byId(panel.id) : null;
  return (
    <dialog ref={ref} className={`panel ${panel?.type ?? ""}`} aria-labelledby="panel-title" data-lenis-prevent onClose={close} onClick={(e) => { if (e.target === e.currentTarget) close(); }}>
      {panel && <div className="panel-in"><button className="panel-x" onClick={close} aria-label="Close">Close</button>{p ? <Detail key={p.id} p={p} note={panel.type === "product" ? panel.note : ""} /> : <Bag />}</div>}
    </dialog>
  );
}

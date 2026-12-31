"use client";
import { useState } from "react";
import { CATEGORIES, PRODUCTS, type Category, type Product } from "@/lib/products";
import { inr } from "@/lib/asset";
import { useStore } from "@/lib/store";
import Turntable from "./Turntable";

export function Card({ p }: { p: Product }) {
  const { openProduct } = useStore();
  return (
    <button className="card" onClick={() => openProduct(p.id)} aria-label={`${p.name}, ${p.line}, ${inr(p.price)}. View details`}>
      <Turntable id={p.id} alt={`${p.name} gift box: ${p.line.toLowerCase()}`} />
      <span className="card-row"><strong>{p.name}</strong><span>{inr(p.price)}</span></span>
      <span className="card-line">{p.line}</span>
    </button>
  );
}
export default function Collections() {
  const [cat, setCat] = useState<Category | "All">("All");
  const list = PRODUCTS.filter((p) => cat === "All" || p.category === cat);
  return (
    <section className="band shop" id="collections">
      <div className="shop-head">
        <h2>Explore the collections</h2>
        <div className="filters" role="group" aria-label="Filter by occasion">
          {(["All", ...CATEGORIES] as const).map((c) => <button key={c} aria-pressed={cat === c} onClick={() => setCat(c)}>{c}</button>)}
        </div>
      </div>
      <div className={`grid n${Math.min(list.length, 4)}`}>{list.map((p) => <Card key={p.id} p={p} />)}</div>
    </section>
  );
}

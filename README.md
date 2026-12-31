# ADARA | Every Gift Carries a Story

A scroll-driven brand film that opens into a working demonstration shop.
Next.js (static export), React, TypeScript, GSAP ScrollTrigger, Lenis, Three.js / React Three Fiber.

```bash
npm install
npm run dev        # http://localhost:3000
npm run build      # static site in out/
npm start          # serve out/
```

For a sub-path host such as GitHub Pages: `NEXT_PUBLIC_BASE=/Chandana-PPT npm run build`.

`node claude-page/build.mjs --disk` makes a copy in `claude-out/` that opens by double-clicking `index.html`.

## How it is put together

| Path | What it does |
| --- | --- |
| `components/film/` | The film engine: streams rendered frames, keeps a small decoded window, scrubs with ScrollTrigger |
| `components/shop/`, `lib/store.tsx` | Collections, turntables, product detail, bag (kept in `localStorage`) |
| `components/sections/` | Brand sections, live card preview, real-time 3D emblem |
| `lib/products.ts` | Demonstration catalogue. Edit names, prices and contents here |
| `lib/logo.ts` | Vector paths traced from the supplied logo |
| `render/` | Blender (Cycles) sources for the film, products and stills |

The film is one continuous path-traced 3D scene, pre-rendered because this lighting and fluid cannot run live on a phone.
There are two cuts, landscape and portrait. Visitors who prefer reduced motion get four stills instead.

## Re-rendering

`pip install bpy scipy scikit-image pillow opencv-python-headless potracer`, set `ADARA_WORK` to a working folder, then run
`trace_logo.py`, `textures.js`, `film.py`, `products.py`, `wedding_still.py` and `pack.py` from `render/`.
Reference photographs and footage (`hi/`, `seq/`) go in the working folder; file names in `film.py` are Pexels IDs.

## Before launch

Products, prices and service descriptions are assumed. The bag and enquiry form are demonstrations: no payment is taken and nothing is sent.

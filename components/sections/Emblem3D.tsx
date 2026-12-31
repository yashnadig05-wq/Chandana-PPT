"use client";
import { useEffect, useMemo, useRef } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { Environment, Lightformer } from "@react-three/drei";
import { SVGLoader } from "three/examples/jsm/loaders/SVGLoader.js";
import { ExtrudeGeometry, type Group } from "three";
import { EMBLEM } from "@/lib/logo";

function Model({ progress }: { progress: { current: number } }) {
  const g = useRef<Group>(null), spin = useRef(0), drag = useRef(0);
  const geo = useMemo(() => {
    const shapes = new SVGLoader().parse(`<svg xmlns="http://www.w3.org/2000/svg"><path fill-rule="evenodd" d="${EMBLEM}"/></svg>`).paths.flatMap((p) => SVGLoader.createShapes(p));
    const e = new ExtrudeGeometry(shapes, { depth: 34, bevelEnabled: true, bevelThickness: 5, bevelSize: 2.6, bevelOffset: -2.6, bevelSegments: 5, curveSegments: 20 });
    e.center(); e.scale(0.0078, -0.0078, 0.0078);
    // the y-flip reverses winding: swap two corners of each triangle and rebuild normals
    const a = e.attributes.position.array, uv = e.attributes.uv.array;
    for (let t = 0; t < a.length; t += 9) for (let k = 0; k < 3; k++) { const s = a[t + 3 + k]; a[t + 3 + k] = a[t + 6 + k]; a[t + 6 + k] = s; }
    void uv; e.computeVertexNormals(); return e;
  }, []);
  useEffect(() => () => geo.dispose(), [geo]);
  useEffect(() => {
    let x = 0, on = false;
    const d = (e: PointerEvent) => { if ((e.target as Element).closest(".finale-3d")) { on = true; x = e.clientX; } };
    const m = (e: PointerEvent) => { if (on) { drag.current += (e.clientX - x) * 0.012; x = e.clientX; } }, u = () => { on = false; };
    addEventListener("pointerdown", d); addEventListener("pointermove", m); addEventListener("pointerup", u); addEventListener("pointercancel", u);
    return () => { removeEventListener("pointerdown", d); removeEventListener("pointermove", m); removeEventListener("pointerup", u); removeEventListener("pointercancel", u); };
  }, []);
  useFrame((s, dt) => {
    if (!g.current) return;
    drag.current *= 1 - Math.min(1, dt * 0.35);
    const goal = (progress.current - 1) * Math.PI * 1.5 + Math.sin(s.clock.elapsedTime * 0.5) * 0.35 + drag.current;
    spin.current += (goal - spin.current) * Math.min(1, dt * 5);
    g.current.rotation.y = spin.current;
  });
  return <group ref={g}><mesh geometry={geo}><meshPhysicalMaterial color="#c3d2a8" roughness={0.22} metalness={0.35} clearcoat={1} clearcoatRoughness={0.08} /></mesh></group>;
}
export default function Emblem3D({ progress, active }: { progress: { current: number }; active: boolean }) {
  return (
    <Canvas frameloop={active ? "always" : "never"} dpr={[1, 1.75]} camera={{ position: [0, 0, 6.2], fov: 32 }} gl={{ antialias: true, alpha: true }}>
      <Environment resolution={256} frames={1}>
        <color attach="background" args={["#2a0f25"]} />
        <Lightformer intensity={5} color="#fff1e0" position={[-4, 3, 3]} scale={[2, 5, 1]} />
        <Lightformer intensity={3} color="#ffb676" position={[5, 1, 1]} scale={[1.4, 6, 1]} />
        <Lightformer intensity={2} color="#e8b7c4" position={[0, -4, 3]} scale={[6, 1, 1]} />
        <Lightformer intensity={3} color="#ffffff" position={[0, 5, -3]} scale={[7, 1.2, 1]} />
      </Environment>
      <directionalLight position={[-3, 4, 5]} intensity={1.6} color="#ffeeda" />
      <Model progress={progress} />
    </Canvas>
  );
}

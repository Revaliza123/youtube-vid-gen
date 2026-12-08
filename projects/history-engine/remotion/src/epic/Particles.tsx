import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import type { Particle } from "./types";
import { rand } from "./util";

/** Deterministic 2.5D particle layer (pure function of the frame). */
export const Particles: React.FC<{ kinds: Particle[]; seed?: number; strength?: number }> = ({ kinds, seed = 1, strength = 1 }) => {
  const f = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const out: React.ReactNode[] = [];
  kinds.forEach((kind, ki) => {
    const base = seed * 101 + ki * 977;
    if (kind === "dust" || kind === "embers" || kind === "sparks") {
      const n = Math.round((kind === "dust" ? 46 : kind === "embers" ? 34 : 24) * strength);
      for (let i = 0; i < n; i++) {
        const r0 = rand(base + i);
        const r1 = rand(base + i * 7 + 1);
        const r2 = rand(base + i * 13 + 2);
        const depth = 0.4 + r2 * 0.9; // nearer particles are bigger and faster
        const speed = (kind === "dust" ? 0.25 : kind === "embers" ? 1.6 : 3.2) * depth;
        const life = kind === "dust" ? 400 : 160 + r1 * 120;
        const age = (f + r0 * life) % life;
        const x = (r0 * W + Math.sin((f + i * 30) / (40 + r1 * 40)) * 40 * depth + (kind === "dust" ? f * 0.15 * depth : 0)) % W;
        const y =
          kind === "dust"
            ? (r1 * H + Math.cos((f + i * 50) / 70) * 30 - f * 0.08 * depth + H) % H
            : H + 20 - age * speed - r1 * 60;
        const size = (kind === "dust" ? 2 + 3 * depth : kind === "embers" ? 3 + 4 * depth : 2 + 2 * depth);
        const fade = kind === "dust" ? 0.35 + 0.4 * Math.sin((f + i * 17) / 25) ** 2 : Math.sin((Math.PI * age) / life);
        const color = kind === "dust" ? "255,236,200" : kind === "embers" ? "255,150,60" : "255,210,120";
        out.push(
          <div
            key={`${kind}-${i}`}
            style={{
              position: "absolute",
              left: x,
              top: y,
              width: size,
              height: size,
              borderRadius: "50%",
              background: `rgba(${color},${(kind === "dust" ? 0.55 : 0.95) * fade})`,
              boxShadow: kind === "dust" ? undefined : `0 0 ${size * 3}px rgba(${color},${0.8 * fade})`,
              filter: depth > 1.1 ? "blur(1.5px)" : undefined,
            }}
          />,
        );
      }
    } else if (kind === "smoke" || kind === "fog") {
      const n = kind === "smoke" ? 7 : 5;
      for (let i = 0; i < n; i++) {
        const r0 = rand(base + i);
        const r1 = rand(base + i * 3 + 9);
        const w = (kind === "smoke" ? 600 : 1500) * (0.7 + r1 * 0.6);
        const h = kind === "smoke" ? w * 0.7 : 260 + r1 * 200;
        const x = ((r0 * (W + w) + f * (0.4 + r1 * 0.6)) % (W + w)) - w;
        const y = kind === "smoke" ? H * (0.1 + 0.6 * r1) - f * 0.25 : H * (0.45 + 0.45 * r1);
        out.push(
          <div
            key={`${kind}-${i}`}
            style={{
              position: "absolute",
              left: x,
              top: y,
              width: w,
              height: h,
              borderRadius: "50%",
              background:
                kind === "smoke"
                  ? "radial-gradient(closest-side, rgba(60,55,50,0.35), rgba(60,55,50,0))"
                  : "radial-gradient(closest-side, rgba(225,220,210,0.22), rgba(225,220,210,0))",
              opacity: strength,
            }}
          />,
        );
      }
    } else if (kind === "rain") {
      for (let i = 0; i < 90 * strength; i++) {
        const r0 = rand(base + i);
        const r1 = rand(base + i * 5);
        const x = (r0 * W + f * 3) % W;
        const y = ((r1 * H + f * 38) % (H + 80)) - 80;
        out.push(<div key={`r-${i}`} style={{ position: "absolute", left: x, top: y, width: 1.5, height: 46, background: "rgba(210,220,235,0.25)", transform: "rotate(8deg)" }} />);
      }
    }
  });
  return <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>{out}</AbsoluteFill>;
};

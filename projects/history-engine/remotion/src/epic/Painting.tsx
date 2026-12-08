import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Particles } from "./Particles";
import type { DioramaSpec, Move, PaintingSpec } from "./types";
import { clamp01, easeInOut, hashStr, lerp } from "./util";

function moveAt(move: Move, k: number, strength: number) {
  // returns scale and translate (as fraction of frame)
  const s = strength;
  switch (move) {
    case "push_in":
      return { sc: lerp(1.04, 1.04 + 0.14 * s, k), tx: 0, ty: 0 };
    case "pull_out":
      return { sc: lerp(1.04 + 0.14 * s, 1.04, k), tx: 0, ty: 0 };
    case "pan_left":
      return { sc: 1.14, tx: lerp(0.045, -0.045, k) * s, ty: 0 };
    case "pan_right":
      return { sc: 1.14, tx: lerp(-0.045, 0.045, k) * s, ty: 0 };
    case "pan_up":
      return { sc: 1.14, tx: 0, ty: lerp(-0.04, 0.04, k) * s };
    case "pan_down":
      return { sc: 1.14, tx: 0, ty: lerp(0.04, -0.04, k) * s };
    case "drift":
      return { sc: lerp(1.08, 1.12, k), tx: lerp(-0.015, 0.015, k) * s, ty: lerp(0.01, -0.01, k) * s };
    default:
      return { sc: 1.05, tx: 0, ty: 0 };
  }
}

const Plate: React.FC<{ src: string; sc: number; tx: number; ty: number; focus: [number, number]; mask?: string; extra?: React.CSSProperties }> = ({
  src,
  sc,
  tx,
  ty,
  focus,
  mask,
  extra,
}) => {
  const { width: W, height: H } = useVideoConfig();
  return (
    <Img
      src={src}
      style={{
        position: "absolute",
        width: W,
        height: H,
        objectFit: "cover",
        transformOrigin: `${focus[0] * 100}% ${focus[1] * 100}%`,
        transform: `translate(${tx * W}px, ${ty * H}px) scale(${sc})`,
        WebkitMaskImage: mask,
        maskImage: mask,
        ...extra,
      }}
    />
  );
};

/** Oil-painting plate with a 2.5D push/pan: the lower plane moves a touch faster than the back plane. */
export const EpicPainting: React.FC<{ spec: PaintingSpec; dur: number; base: string; id: string }> = ({ spec, dur, base, id }) => {
  const f = useCurrentFrame();
  const k = easeInOut(clamp01(f / Math.max(1, dur + 12)));
  const st = spec.strength ?? 1;
  const m = moveAt(spec.move ?? "push_in", k, st);
  const focus = spec.focus ?? [0.5, 0.5];
  const src = staticFile(`${base}/${spec.image}`);
  const fg = moveAt(spec.move ?? "push_in", k, st * 1.35);
  const flick = spec.particles?.includes("embers") ? 0.06 * Math.sin(f / 3.3) + 0.04 * Math.sin(f / 1.7) : 0;
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <Plate src={src} sc={m.sc} tx={m.tx} ty={m.ty} focus={focus} />
      {spec.move !== "hold" ? (
        <Plate
          src={src}
          sc={fg.sc + 0.006}
          tx={fg.tx}
          ty={fg.ty}
          focus={focus}
          mask="linear-gradient(to bottom, transparent 0%, transparent 58%, black 78%)"
        />
      ) : null}
      <AbsoluteFill
        style={{
          background: "radial-gradient(ellipse at 50% 45%, rgba(255,190,110,0.10), rgba(0,0,0,0) 60%)",
          opacity: 1 + flick * 6,
          mixBlendMode: "screen",
        }}
      />
      {spec.particles?.length ? <Particles kinds={spec.particles} seed={hashStr(id) % 997} /> : null}
    </AbsoluteFill>
  );
};

/** Miniature / diorama look: the plate sits on a tilted 3D plane that the camera glides over. */
export const EpicDiorama: React.FC<{ spec: DioramaSpec; dur: number; base: string; id: string }> = ({ spec, dur, base, id }) => {
  const f = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const k = easeInOut(clamp01(f / Math.max(1, dur + 12)));
  const g = spec.glide ?? "orbit_left";
  const rx = g === "crane_down" ? lerp(18, 7, k) : lerp(12, 9, k);
  const ry = g === "orbit_left" ? lerp(5, -5, k) : g === "orbit_right" ? lerp(-5, 5, k) : 0;
  const tz = g === "forward" ? lerp(0, 160, k) : lerp(20, 90, k);
  const focus = spec.focus ?? [0.5, 0.55];
  return (
    <AbsoluteFill style={{ backgroundColor: "#0b0805", overflow: "hidden", perspective: 1400, perspectiveOrigin: "50% 35%" }}>
      <div
        style={{
          position: "absolute",
          left: -W * 0.14,
          top: -H * 0.1,
          width: W * 1.28,
          height: H * 1.28,
          transformStyle: "preserve-3d",
          transformOrigin: `${focus[0] * 100}% ${focus[1] * 100}%`,
          transform: `rotateX(${rx}deg) rotateY(${ry}deg) translateZ(${tz}px)`,
        }}
      >
        <Img src={staticFile(`${base}/${spec.image}`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </div>
      {/* tilt-shift: blur top and bottom bands for the miniature feel */}
      <AbsoluteFill
        style={{
          backdropFilter: "blur(5px)",
          WebkitMaskImage: "linear-gradient(to bottom, black 0%, transparent 28%, transparent 72%, black 100%)",
          maskImage: "linear-gradient(to bottom, black 0%, transparent 28%, transparent 72%, black 100%)",
        }}
      />
      <Particles kinds={spec.particles?.length ? spec.particles : ["dust"]} seed={hashStr(id) % 991} strength={0.8} />
    </AbsoluteFill>
  );
};

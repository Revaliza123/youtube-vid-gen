import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import type { ArtefactImage, ArtefactRender, ArtefactSpec } from "./types";
import { clamp01, easeInOut, easeOut, lerp, LINA, LINB, PALETTE, ramp, rand, SERIF } from "./util";

/* ------------------------- procedural stand-ins ------------------------- */

const Tablet: React.FC<{ r: Extract<ArtefactRender, { kind: "tablet" }>; frame: number }> = ({ r, frame }) => {
  const leaf = r.shape === "leaf";
  const w = leaf ? 1380 : 900;
  const h = leaf ? 420 : 760;
  const font = r.script === "lina" ? LINA : LINB;
  const fs = leaf ? 78 : 86;
  return (
    <div
      style={{
        position: "relative",
        width: w,
        height: h,
        borderRadius: leaf ? "46% 54% 50% 50% / 30% 26% 74% 70%" : "9% 11% 10% 12% / 8% 9% 11% 10%",
        backgroundImage: `url(${staticFile("epic/clay.jpg")})`,
        backgroundSize: "cover",
        boxShadow: "inset -18px -24px 40px rgba(40,20,5,0.55), inset 14px 16px 30px rgba(255,220,170,0.25), 30px 40px 70px rgba(0,0,0,0.7)",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        padding: leaf ? "0 120px" : "60px 80px",
        gap: leaf ? 6 : 26,
        filter: r.tint === "cold" ? "grayscale(0.5) brightness(0.6) hue-rotate(170deg) saturate(0.6)" : undefined,
      }}
    >
      {r.lines.map((ln, i) => (
        <div
          key={i}
          style={{
            position: "relative",
            fontFamily: font,
            fontSize: fs,
            letterSpacing: "0.12em",
            color: "rgba(58,33,15,0.92)",
            textShadow: "2px 3px 0 rgba(255,214,160,0.45), -1px -1px 1px rgba(20,8,0,0.6)",
            whiteSpace: "nowrap",
            borderBottom: leaf ? undefined : "2px solid rgba(70,40,20,0.35)",
            paddingBottom: leaf ? 0 : 8,
          }}
        >
          {ln}
          {r.underline === i ? (
            <div
              style={{
                position: "absolute",
                left: 0,
                bottom: -6,
                height: 6,
                width: `${100 * ramp(frame, 40, 70, easeOut)}%`,
                background: PALETTE.gold,
                boxShadow: `0 0 14px ${PALETTE.goldBright}`,
              }}
            />
          ) : null}
        </div>
      ))}
    </div>
  );
};

/** A few of the commonest Indus signs, drawn as simple strokes (jar, fish, strokes, arrow-like). */
const INDUS_SIGNS: Record<string, string> = {
  jar: "M-14 -22 L14 -22 M-12 -22 Q-16 10 0 22 Q16 10 12 -22 M-20 -14 h6 M14 -14 h6",
  fish: "M-16 0 Q0 -16 16 0 Q0 16 -16 0 M16 0 L24 -9 M16 0 L24 9",
  ii: "M-6 -20 V20 M6 -20 V20",
  iii: "M-12 -20 V20 M0 -20 V20 M12 -20 V20",
  man: "M0 -22 a5 5 0 1 0 0.1 0 M0 -12 V8 M-12 -4 H12 M0 8 L-10 22 M0 8 L10 22",
  wheel: "M0 0 m-16 0 a16 16 0 1 0 32 0 a16 16 0 1 0 -32 0 M-16 0 H16 M0 -16 V16",
  cup: "M-14 -14 Q-14 16 0 16 Q14 16 14 -14",
};

const Seal: React.FC<{ r: Extract<ArtefactRender, { kind: "seal" }>; frame: number }> = ({ r, frame }) => {
  const signs = r.signs ?? ["jar", "fish", "ii", "wheel", "cup"];
  const animal = r.animal ?? "bull";
  return (
    <div
      style={{
        width: 760,
        height: 760,
        borderRadius: 26,
        background: "radial-gradient(circle at 35% 30%, #e3dccb, #b9ad95 60%, #8c816c)",
        boxShadow: "inset -20px -26px 40px rgba(40,30,10,0.55), inset 16px 16px 30px rgba(255,255,240,0.45), 30px 40px 80px rgba(0,0,0,0.75)",
        position: "relative",
      }}
    >
      <svg width={760} height={760} viewBox="-380 -380 760 760" style={{ position: "absolute" }}>
        <g stroke="rgba(60,45,25,0.85)" strokeWidth={7} fill="none" strokeLinecap="round" strokeLinejoin="round" style={{ filter: "drop-shadow(3px 4px 0 rgba(255,250,230,0.5))" }}>
          {signs.map((s, i) => {
            const x = 220 - i * 110; // Indus is read right to left
            const lit = r.highlight?.includes(i) ? ramp(frame, 20 + i * 6, 34 + i * 6) : 0;
            return (
              <g key={i} transform={`translate(${x} -250) scale(2.1)`}>
                {lit > 0 ? <circle r={30} fill={`rgba(243,213,138,${0.45 * lit})`} stroke="none" /> : null}
                <path d={INDUS_SIGNS[s] ?? INDUS_SIGNS.ii} strokeWidth={3.4} />
              </g>
            );
          })}
          {animal === "bull" ? (
            <path d="M-230 120 Q-200 20 -60 30 Q60 40 140 10 Q170 -40 220 -60 M220 -60 Q150 -150 120 -110 M140 10 Q200 40 190 110 M-200 110 V250 M-120 120 V250 M80 100 V250 M150 100 V250 M-230 120 Q-280 150 -260 230" />
          ) : animal === "elephant" ? (
            <path d="M-240 200 V40 Q-220 -80 -40 -80 Q120 -80 170 0 Q220 60 210 230 M170 0 Q260 30 250 180 M-200 200 V260 M-80 120 V260 M60 120 V260 M150 120 V260" />
          ) : animal === "tiger" ? (
            <path d="M-240 120 Q-200 20 -40 40 Q100 50 170 -20 Q230 -40 240 20 Q220 80 160 60 M-200 120 V250 M-110 120 V250 M80 100 V250 M150 90 V250 M-240 120 Q-300 60 -280 0 M-120 50 l20 40 M-60 50 l20 40 M0 50 l20 40 M60 40 l20 40" />
          ) : null}
        </g>
      </svg>
    </div>
  );
};

const Disc: React.FC = () => {
  const stamps: React.ReactNode[] = [];
  for (let i = 0; i < 120; i++) {
    const a = i * 0.36;
    const rr = 40 + i * 2.6;
    if (rr > 330) break;
    stamps.push(<circle key={i} cx={Math.cos(a) * rr} cy={Math.sin(a) * rr} r={9 + rand(i) * 6} fill="rgba(70,40,15,0.55)" />);
  }
  const spiral: string[] = [];
  for (let i = 0; i < 400; i++) {
    const a = i * 0.05;
    const rr = 20 + a * 13.5;
    if (rr > 350) break;
    spiral.push(`${(Math.cos(a) * rr).toFixed(1)},${(Math.sin(a) * rr).toFixed(1)}`);
  }
  return (
    <div
      style={{
        width: 760,
        height: 760,
        borderRadius: "50%",
        backgroundImage: `url(${staticFile("epic/clay.jpg")})`,
        backgroundSize: "cover",
        boxShadow: "inset -22px -26px 50px rgba(40,20,5,0.6), inset 18px 18px 36px rgba(255,220,170,0.3), 30px 40px 80px rgba(0,0,0,0.8)",
      }}
    >
      <svg width={760} height={760} viewBox="-380 -380 760 760">
        <polyline points={spiral.join(" ")} fill="none" stroke="rgba(60,30,10,0.7)" strokeWidth={4} />
        {stamps}
      </svg>
    </div>
  );
};

const Stand: React.FC<{ img: ArtefactImage; frame: number }> = ({ img, frame }) => {
  const r = img.render!;
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", background: "radial-gradient(ellipse at 50% 45%, #3a2b1c 0%, #120c07 70%)" }}>
      {r.kind === "tablet" ? <Tablet r={r} frame={frame} /> : r.kind === "seal" ? <Seal r={r} frame={frame} /> : <Disc />}
    </AbsoluteFill>
  );
};

/** An artefact image drawn into a box of any size (used by comparison cards). */
export const ArtefactThumb: React.FC<{ img: ArtefactImage; w: number; h: number; base: string; frame: number }> = ({ img, w, h, base, frame }) => {
  if (img.src) return <Img src={staticFile(`${base}/${img.src}`)} style={{ width: w, height: h, objectFit: "cover", borderRadius: 4 }} />;
  const scale = Math.min(w / 1920, h / 1080) * 1.25;
  return (
    <div style={{ width: w, height: h, overflow: "hidden", position: "relative", borderRadius: 4 }}>
      <div style={{ position: "absolute", left: (w - 1920 * scale) / 2, top: (h - 1080 * scale) / 2, width: 1920, height: 1080, transform: `scale(${scale})`, transformOrigin: "0 0" }}>
        {img.render ? <Stand img={img} frame={frame} /> : <MissingPhoto img={img} />}
      </div>
    </div>
  );
};

/** No photo yet: a museum-vitrine plate that names the object and flags the rights check. */
const MissingPhoto: React.FC<{ img: ArtefactImage }> = ({ img }) => (
  <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", background: "radial-gradient(ellipse at 50% 38%, #3b2e20 0%, #0e0a06 72%)" }}>
    <div style={{ width: 760, height: 470, border: "2px solid rgba(217,178,95,0.55)", borderRadius: 6, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 22, background: "rgba(0,0,0,0.25)" }}>
      <div style={{ fontFamily: SERIF, fontSize: 52, color: PALETTE.cream, textAlign: "center", padding: "0 40px", lineHeight: 1.1 }}>{img.title}</div>
      {img.museum ? <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 30, color: "rgba(239,227,198,0.75)" }}>{img.museum}</div> : null}
      <div style={{ fontFamily: SERIF, fontSize: 24, letterSpacing: "0.2em", color: PALETTE.gold, textTransform: "uppercase", marginTop: 18 }}>Museum photo pending · licence check</div>
    </div>
  </AbsoluteFill>
);

const Light: React.FC<{ kind: ArtefactSpec["light"]; k: number; frame: number }> = ({ kind, k, frame }) => {
  if (!kind || kind === "none") return null;
  if (kind === "raking" || kind === "sweep") {
    const x = lerp(-40, 140, kind === "sweep" ? k : 0.3 + 0.4 * k);
    return (
      <AbsoluteFill
        style={{
          background: `linear-gradient(105deg, rgba(0,0,0,0.55) ${x - 45}%, rgba(255,214,150,0.28) ${x}%, rgba(0,0,0,0.5) ${x + 45}%)`,
          mixBlendMode: "overlay",
        }}
      />
    );
  }
  if (kind === "rim") {
    return <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 35%, rgba(0,0,0,0.85) 75%)", opacity: 0.6 + 0.4 * k }} />;
  }
  // warm_to_cold: the warm light slides off to the right, leaving cold shadow
  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(90deg, rgba(20,40,70,${0.65 * k}) 0%, rgba(20,40,70,${0.65 * k}) ${lerp(0, 50, k)}%, rgba(255,190,110,0.18) ${lerp(10, 75, k)}%, rgba(0,0,0,0.35) 100%)`,
        mixBlendMode: "multiply",
        opacity: 0.9 + 0.1 * Math.sin(frame / 20),
      }}
    />
  );
};

export const EpicArtefact: React.FC<{ spec: ArtefactSpec; dur: number; base: string }> = ({ spec, dur, base }) => {
  const frame = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const n = spec.images.length;
  const seg = dur / n;
  const idx = Math.min(n - 1, Math.floor(frame / seg));
  const local = frame - idx * seg;
  const img = spec.images[idx];
  const k = easeInOut(clamp01(local / Math.max(1, seg + 8)));
  const move = spec.move ?? "push_in";
  const sc = move === "pull_out" ? lerp(1.2, 1.04, k) : move === "hold" ? 1.03 : lerp(1.04, 1.2, k);
  const tx = move === "pan_left" ? lerp(0.04, -0.04, k) : move === "pan_right" ? lerp(-0.04, 0.04, k) : 0;
  const ty = move === "pan_down" ? lerp(0.04, -0.04, k) : move === "pan_up" ? lerp(-0.04, 0.04, k) : 0;
  const focus = img.focus ?? [0.5, 0.5];
  const fadeBlack = spec.fadeToBlack ? ramp(frame, dur * 0.6, dur) : 0;
  const photo = img.src ? staticFile(`${base}/${img.src}`) : null;
  const caption = [img.title, img.museum, img.credit, img.licence].filter(Boolean).join(" · ");
  const isIllustration = !photo && !!img.render;

  return (
    <AbsoluteFill style={{ backgroundColor: "#0a0705", overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          transformOrigin: `${focus[0] * 100}% ${focus[1] * 100}%`,
          transform: `translate(${tx * W}px, ${ty * H}px) scale(${sc})`,
        }}
      >
        {photo ? (
          <Img src={photo} style={{ width: W, height: H, objectFit: "contain", background: "radial-gradient(ellipse at center, #2a2016, #0a0705 75%)" }} />
        ) : img.render ? (
          <Stand img={img} frame={local} />
        ) : (
          <MissingPhoto img={img} />
        )}
        {spec.marks?.length ? (
          <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
            {spec.marks.map((m, i) => {
              const p = ramp(local, (m.t ?? 0.35) * seg, (m.t ?? 0.35) * seg + 18, easeOut);
              const x = m.x * W;
              const y = m.y * H;
              const w = (m.w ?? 0.15) * W;
              const h = (m.h ?? 0.1) * H;
              const stroke = { stroke: PALETTE.goldBright, strokeWidth: 6, fill: "none", strokeLinecap: "round" as const, style: { filter: `drop-shadow(0 0 8px ${PALETTE.gold})` } };
              if (m.kind === "circle") {
                const c = Math.PI * (w + h);
                return <ellipse key={i} cx={x} cy={y} rx={w / 2} ry={h / 2} strokeDasharray={c} strokeDashoffset={c * (1 - p)} {...stroke} />;
              }
              if (m.kind === "underline") return <path key={i} d={`M${x} ${y} h${w * p}`} {...stroke} />;
              if (m.kind === "highlight") return <rect key={i} x={x - w / 2} y={y - h / 2} width={w} height={h} rx={10} opacity={p} {...stroke} />;
              // arrow_rtl
              return (
                <g key={i} opacity={p > 0 ? 1 : 0}>
                  <path d={`M${x + w} ${y} H${x + w - w * p}`} {...stroke} />
                  <path d={`M${x + w - w * p} ${y} l22 -14 M${x + w - w * p} ${y} l22 14`} {...stroke} />
                </g>
              );
            })}
          </svg>
        ) : null}
      </AbsoluteFill>
      <Light kind={spec.light ?? (photo ? "raking" : "none")} k={k} frame={frame} />
      {caption ? (
        <div
          style={{
            position: "absolute",
            right: 70,
            bottom: 64,
            maxWidth: 900,
            textAlign: "right",
            fontFamily: SERIF,
            fontStyle: "italic",
            fontSize: 25,
            color: "rgba(239,227,198,0.82)",
            textShadow: "0 2px 6px rgba(0,0,0,0.8)",
            opacity: ramp(local, 8, 22),
          }}
        >
          {caption}
          {isIllustration ? <span style={{ fontStyle: "normal", color: PALETTE.gold }}> · illustration</span> : null}
        </div>
      ) : null}
      {fadeBlack > 0 ? <AbsoluteFill style={{ backgroundColor: "#000", opacity: fadeBlack }} /> : null}
    </AbsoluteFill>
  );
};

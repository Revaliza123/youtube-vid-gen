import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import type { EpicSubtitle, Overlay } from "./types";
import { DISPLAY, easeOut, easeOutExpo, PALETTE, ramp, SERIF } from "./util";

/** Roll every number inside a string ("≈1,400 signs" -> counts 0..1400). */
function rollNumbers(text: string, k: number) {
  return text.replace(/\d[\d,]*(\.\d+)?/g, (m) => {
    const v = parseFloat(m.replace(/,/g, ""));
    if (!isFinite(v) || v < 10) return m;
    const dec = m.includes(".") ? m.split(".")[1].length : 0;
    return (v * k).toLocaleString("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec, useGrouping: m.includes(",") });
  });
}

const OverlayItem: React.FC<{ o: Overlay; dur: number }> = ({ o, dur }) => {
  const f = useCurrentFrame();
  const at = (o.at ?? 0.08) * dur;
  const k = ramp(f, at, at + 16, easeOut);
  const out = 1 - ramp(f, dur - 10, dur);
  if (k <= 0) return null;
  const shadow = "0 2px 10px rgba(0,0,0,0.85), 0 0 2px rgba(0,0,0,0.9)";
  if (o.kind === "DATE") {
    return (
      <div style={{ position: "absolute", left: 110, bottom: 110, opacity: k * out }}>
        <div style={{ fontFamily: SERIF, fontSize: 44, color: PALETTE.cream, textShadow: shadow, letterSpacing: "0.04em", transform: `translateX(${(1 - k) * -20}px)` }}>{o.text}</div>
        <div style={{ height: 2, marginTop: 8, width: `${100 * ramp(f, at + 4, at + 24, easeOut)}%`, background: PALETTE.gold, boxShadow: "0 1px 4px rgba(0,0,0,0.8)" }} />
      </div>
    );
  }
  if (o.kind === "NAMEPLATE") {
    return (
      <div style={{ position: "absolute", left: 110, bottom: 120, opacity: k * out, display: "flex", gap: 22, alignItems: "stretch" }}>
        <div style={{ width: 4, background: PALETTE.gold, transform: `scaleY(${k})`, transformOrigin: "bottom" }} />
        <div style={{ transform: `translateX(${(1 - k) * -24}px)` }}>
          <div style={{ fontFamily: DISPLAY, fontSize: 50, color: PALETTE.cream, textShadow: shadow }}>{o.text}</div>
          {o.sub ? <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 34, color: PALETTE.gold, textShadow: shadow }}>{o.sub}</div> : null}
        </div>
      </div>
    );
  }
  if (o.kind === "NUMBER") {
    const roll = ramp(f, at, at + dur * 0.5, easeOutExpo);
    return (
      <div style={{ position: "absolute", right: 110, top: 100, opacity: k * out, textAlign: "right" }}>
        <div style={{ fontFamily: DISPLAY, fontSize: 56, color: PALETTE.goldBright, textShadow: shadow, fontVariantNumeric: "tabular-nums" }}>{rollNumbers(o.text, roll)}</div>
        {o.sub ? <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 30, color: PALETTE.cream, textShadow: shadow }}>{o.sub}</div> : null}
      </div>
    );
  }
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 90, textAlign: "center", opacity: k * out, fontFamily: SERIF, fontStyle: "italic", fontSize: 38, color: PALETTE.cream, textShadow: shadow }}>{o.text}</div>
  );
};

export const Overlays: React.FC<{ items: Overlay[]; dur: number }> = ({ items, dur }) => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    {items.map((o, i) => (
      <OverlayItem key={i} o={o} dur={dur} />
    ))}
  </AbsoluteFill>
);

export const Subtitles: React.FC<{ subs: EpicSubtitle[] }> = ({ subs }) => {
  const f = useCurrentFrame();
  const s = subs.find((x) => f >= x.from && f < x.to);
  if (!s) return null;
  const k = Math.min(ramp(f, s.from, s.from + 4), 1 - ramp(f, s.to - 4, s.to));
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 46, pointerEvents: "none" }}>
      <div
        style={{
          maxWidth: 1500,
          textAlign: "center",
          fontFamily: SERIF,
          fontSize: 40,
          lineHeight: 1.25,
          color: "#fff",
          background: "rgba(0,0,0,0.45)",
          padding: "6px 22px",
          borderRadius: 6,
          opacity: k,
        }}
      >
        {s.text}
      </div>
    </AbsoluteFill>
  );
};

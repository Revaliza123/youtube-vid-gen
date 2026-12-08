import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ArtefactThumb } from "./Artefact";
import type { CardSpec } from "./types";
import { clamp01, DISPLAY, easeOut, easeOutExpo, LINA, LINB, PALETTE, ramp, SERIF } from "./util";

const GOLD = PALETTE.gold;
const CREAM = PALETTE.cream;

/** Dark parchment with an ornate thin gold frame. */
const Frame: React.FC<{ children: React.ReactNode; k?: number }> = ({ children, k = 1 }) => {
  const { width: W, height: H } = useVideoConfig();
  const c = 2 * (W - 160 + H - 160);
  return (
    <AbsoluteFill style={{ backgroundColor: PALETTE.night }}>
      <Img src={staticFile("epic/dark_paper.jpg")} style={{ position: "absolute", width: W, height: H, objectFit: "cover" }} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <rect x={80} y={80} width={W - 160} height={H - 160} fill="none" stroke={GOLD} strokeWidth={2} opacity={0.75} strokeDasharray={c} strokeDashoffset={c * (1 - k)} />
        <rect x={92} y={92} width={W - 184} height={H - 184} fill="none" stroke={GOLD} strokeWidth={0.8} opacity={0.5 * k} />
        {[
          [80, 80, 1, 1],
          [W - 80, 80, -1, 1],
          [80, H - 80, 1, -1],
          [W - 80, H - 80, -1, -1],
        ].map(([x, y, sx, sy], i) => (
          <g key={i} transform={`translate(${x} ${y}) scale(${sx} ${sy})`} opacity={k} stroke={GOLD} fill="none" strokeWidth={1.6}>
            <path d="M0 40 Q0 0 40 0 M12 52 Q12 12 52 12" />
            <circle cx={22} cy={22} r={5} fill={GOLD} stroke="none" />
          </g>
        ))}
      </svg>
      {children}
    </AbsoluteFill>
  );
};

const Rule: React.FC<{ k: number; w?: number }> = ({ k, w = 520 }) => (
  <svg width={w} height={24} style={{ overflow: "visible" }}>
    <path d={`M${w / 2 - (w / 2) * k} 12 H${w / 2 + (w / 2) * k}`} stroke={GOLD} strokeWidth={1.5} />
    <path d={`M${w / 2} 4 l8 8 l-8 8 l-8 -8z`} fill={GOLD} opacity={k} />
  </svg>
);

const center: React.CSSProperties = { alignItems: "center", justifyContent: "center", flexDirection: "column", display: "flex" };

const reveal = (f: number, at: number, len = 14) => {
  const k = ramp(f, at, at + len, easeOut);
  return { opacity: k, transform: `translateY(${(1 - k) * 18}px)`, filter: k < 1 ? `blur(${(1 - k) * 6}px)` : undefined } as React.CSSProperties;
};

const fmt = (v: number, d = 0) => v.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });

export const EpicCard: React.FC<{ spec: CardSpec; dur: number; base: string }> = ({ spec, dur, base }) => {
  const f = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const frameK = ramp(f, 0, 24, easeOut);

  switch (spec.kind) {
    case "title": {
      const sc = interpolate(f, [0, dur], [1, 1.05]);
      return (
        <Frame k={frameK}>
          <AbsoluteFill style={{ ...center, transform: `scale(${sc})`, gap: 26 }}>
            <div style={{ ...reveal(f, 6, 22), fontFamily: DISPLAY, fontWeight: 600, fontSize: 92, color: GOLD, textAlign: "center", lineHeight: 1.12, maxWidth: 1500, letterSpacing: "0.04em", textShadow: "0 0 30px rgba(217,178,95,0.35)" }}>
              {spec.title}
            </div>
            <Rule k={ramp(f, 18, 40, easeOut)} w={700} />
            {spec.subtitle ? <div style={{ ...reveal(f, 30), fontFamily: SERIF, fontStyle: "italic", fontSize: 40, color: CREAM }}>{spec.subtitle}</div> : null}
          </AbsoluteFill>
        </Frame>
      );
    }
    case "chapter":
      return (
        <Frame k={frameK}>
          <AbsoluteFill style={{ ...center, gap: 18 }}>
            <div style={{ ...reveal(f, 4, 18), fontFamily: DISPLAY, fontSize: 120, color: GOLD, letterSpacing: "0.1em" }}>{spec.numeral}</div>
            <Rule k={ramp(f, 12, 32, easeOut)} />
            <div style={{ ...reveal(f, 16, 18), fontFamily: SERIF, fontSize: 76, color: CREAM, textAlign: "center", maxWidth: 1500 }}>{spec.title}</div>
          </AbsoluteFill>
        </Frame>
      );
    case "quote": {
      const n = spec.lines.length + (spec.translation?.length ?? 0);
      const step = Math.max(10, (dur * 0.6) / Math.max(1, n));
      const insc = spec.style === "inscription";
      return (
        <Frame k={frameK}>
          <AbsoluteFill style={{ ...center, padding: "0 220px", gap: 16 }}>
            <div style={{ fontFamily: SERIF, fontSize: 150, color: GOLD, opacity: 0.35 * frameK, lineHeight: 0.6, alignSelf: "flex-start" }}>“</div>
            {spec.lines.map((l, i) => (
              <div key={i} style={{ ...reveal(f, 8 + i * step, 18), fontFamily: SERIF, fontStyle: insc ? "normal" : "italic", fontSize: insc ? 56 : 58, color: insc ? GOLD : CREAM, textAlign: "center", lineHeight: 1.25, letterSpacing: insc ? "0.06em" : undefined }}>
                {l}
              </div>
            ))}
            {spec.translation?.map((l, i) => (
              <div key={`t${i}`} style={{ ...reveal(f, 8 + (spec.lines.length + i) * step, 18), fontFamily: SERIF, fontStyle: "italic", fontSize: 50, color: CREAM, textAlign: "center" }}>
                {l}
              </div>
            ))}
            <div style={{ height: 18 }} />
            <Rule k={ramp(f, 8 + n * step, 8 + n * step + 16, easeOut)} w={360} />
            <div style={{ ...reveal(f, 12 + n * step, 18), fontFamily: SERIF, fontSize: 32, color: GOLD, letterSpacing: "0.08em", textAlign: "center" }}>{spec.attribution}</div>
          </AbsoluteFill>
        </Frame>
      );
    }
    case "number": {
      const k = ramp(f, 6, dur * 0.65, easeOutExpo);
      const back = spec.backdrop ?? "none";
      const pull = interpolate(f, [0, dur], [1.25, 1]);
      return (
        <Frame k={frameK}>
          {back !== "none" ? (
            <AbsoluteFill style={{ transform: `scale(${pull})`, opacity: 0.32, display: "flex", flexWrap: "wrap", alignContent: "center", justifyContent: "center", gap: 10, padding: 60 }}>
              {Array.from({ length: 160 }).map((_, i) => (
                <div key={i} style={{ width: back === "cards" ? 120 : 80, height: 80, background: back === "cards" ? "#d8c69c" : "#bfb39a", borderRadius: back === "cards" ? 3 : 8, opacity: ramp(f, (i % 40) * 0.6, (i % 40) * 0.6 + 8) }}>
                  {back === "cards" ? <div style={{ margin: "14px 10px", height: 3, background: "rgba(80,50,20,0.5)", boxShadow: "0 14px 0 rgba(80,50,20,0.35), 0 28px 0 rgba(80,50,20,0.35)" }} /> : null}
                </div>
              ))}
            </AbsoluteFill>
          ) : null}
          <AbsoluteFill style={{ ...center, gap: 14 }}>
            <div style={{ fontFamily: DISPLAY, fontSize: 190, color: GOLD, fontVariantNumeric: "tabular-nums", textShadow: "0 0 40px rgba(0,0,0,0.9), 0 0 30px rgba(217,178,95,0.35)" }}>
              {spec.prefix ?? ""}
              {fmt(spec.value * k, spec.decimals ?? 0)}
              {spec.suffix ?? ""}
            </div>
            <div style={{ ...reveal(f, 20), fontFamily: SERIF, fontSize: 54, color: CREAM, textShadow: "0 2px 10px #000" }}>{spec.label}</div>
          </AbsoluteFill>
        </Frame>
      );
    }
    case "text": {
      const st = spec.stamp ? ramp(f, dur * 0.3, dur * 0.3 + 6) : 0;
      const shake = spec.stamp && f > dur * 0.3 + 6 && f < dur * 0.3 + 14 ? Math.sin(f * 3) * 4 : 0;
      return (
        <Frame k={frameK}>
          <AbsoluteFill style={{ ...center, gap: 24, transform: `translate(${shake}px, ${shake / 2}px)` }}>
            <div style={{ ...reveal(f, 6, 20), fontFamily: SERIF, fontSize: 96, color: CREAM, textAlign: "center", maxWidth: 1500 }}>{spec.text}</div>
            {spec.sub ? <div style={{ ...reveal(f, 18), fontFamily: SERIF, fontStyle: "italic", fontSize: 40, color: GOLD }}>{spec.sub}</div> : null}
          </AbsoluteFill>
          {spec.stamp ? (
            <AbsoluteFill style={center}>
              <div
                style={{
                  opacity: st,
                  transform: `rotate(-12deg) scale(${2.2 - 1.2 * st})`,
                  border: `8px solid ${PALETTE.red}`,
                  color: PALETTE.red,
                  fontFamily: DISPLAY,
                  fontWeight: 600,
                  fontSize: 110,
                  padding: "6px 40px",
                  letterSpacing: "0.12em",
                  mixBlendMode: "screen",
                  textShadow: "0 0 2px rgba(163,53,42,0.6)",
                  marginTop: 220,
                }}
              >
                {spec.stamp}
              </div>
            </AbsoluteFill>
          ) : null}
        </Frame>
      );
    }
    case "table": {
      const rows = spec.rows.length;
      const step = (dur * 0.6) / Math.max(1, rows);
      const cell = (v: string, at: number) => {
        const k = ramp(f, at, at + 10, easeOut);
        const col = v === "✓" ? "#8fbf6a" : v === "✗" ? "#d0533f" : CREAM;
        return (
          <div style={{ opacity: k, transform: `scale(${0.6 + 0.4 * k})`, fontFamily: SERIF, fontSize: v.length <= 2 ? 72 : 40, color: col, textAlign: "center" }}>{v}</div>
        );
      };
      return (
        <Frame k={frameK}>
          <AbsoluteFill style={{ ...center }}>
            <div style={{ display: "grid", gridTemplateColumns: `420px repeat(${spec.columns.length}, 300px)`, rowGap: 30, columnGap: 10, alignItems: "center" }}>
              <div />
              {spec.columns.map((c, i) => (
                <div key={c} style={{ ...reveal(f, 4 + i * 4), fontFamily: DISPLAY, fontSize: 40, color: GOLD, textAlign: "center", borderBottom: `1.5px solid ${GOLD}`, paddingBottom: 12 }}>
                  {c}
                </div>
              ))}
              {spec.rows.map((r, ri) => (
                <React.Fragment key={r.label}>
                  <div style={{ ...reveal(f, 12 + ri * step), fontFamily: SERIF, fontStyle: "italic", fontSize: 42, color: CREAM }}>{r.label}</div>
                  {r.cells.map((v, ci) => (
                    <div key={ci}>{cell(v, 16 + ri * step + ci * 5)}</div>
                  ))}
                </React.Fragment>
              ))}
            </div>
          </AbsoluteFill>
        </Frame>
      );
    }
    case "signgroups": {
      const font = spec.script === "lina" ? LINA : LINB;
      const step = (dur * 0.5) / Math.max(1, spec.groups.length);
      return (
        <Frame k={frameK}>
          <AbsoluteFill style={{ ...center, gap: 46 }}>
            {spec.groups.map((g, gi) => {
              const glyphs = Array.from(g.glyphs);
              const syl = g.translit.split("-");
              return (
                <div key={gi} style={{ ...reveal(f, 6 + gi * 6), display: "flex", gap: 26, alignItems: "flex-end" }}>
                  {glyphs.map((ch, i) => {
                    const hi = g.highlightFrom !== undefined && i >= g.highlightFrom ? ramp(f, 20 + gi * step, 32 + gi * step) : 0;
                    return (
                      <div key={i} style={{ display: "flex", flexDirection: "column", alignItems: "center", width: 120 }}>
                        <div style={{ fontFamily: font, fontSize: 96, color: hi > 0 ? `rgb(${217 + 30 * hi},${178 - 40 * hi},${95 - 50 * hi})` : CREAM, textShadow: hi > 0 ? `0 0 ${24 * hi}px rgba(217,138,43,${hi})` : undefined }}>{ch}</div>
                        <div style={{ fontFamily: SERIF, fontSize: 34, color: hi > 0 ? PALETTE.amber : "rgba(239,227,198,0.7)", letterSpacing: "0.05em" }}>{syl[i] ?? ""}</div>
                      </div>
                    );
                  })}
                </div>
              );
            })}
            {spec.caption ? <div style={{ ...reveal(f, dur * 0.55), fontFamily: SERIF, fontStyle: "italic", fontSize: 36, color: GOLD }}>{spec.caption}</div> : null}
          </AbsoluteFill>
        </Frame>
      );
    }
    case "signpairs": {
      const step = (dur * 0.6) / Math.max(1, spec.pairs.length);
      return (
        <Frame k={frameK}>
          <AbsoluteFill style={{ ...center, gap: 10 }}>
            <div style={{ display: "flex", width: 1100, justifyContent: "space-between", fontFamily: DISPLAY, fontSize: 38, color: GOLD, marginBottom: 20 }}>
              <span>{spec.leftLabel}</span>
              <span>{spec.rightLabel}</span>
            </div>
            {spec.pairs.map((p, i) => {
              const k = ramp(f, 8 + i * step, 8 + i * step + 14, easeOut);
              return (
                <div key={i} style={{ display: "flex", width: 1100, alignItems: "center", justifyContent: "space-between", opacity: ramp(f, 4 + i * step, 10 + i * step) }}>
                  <span style={{ fontFamily: LINA, fontSize: 92, color: CREAM, width: 140, textAlign: "center" }}>{p.a}</span>
                  <svg width={640} height={60}>
                    <path d={`M10 30 H${10 + 620 * k}`} stroke={GOLD} strokeWidth={2} strokeDasharray="6 6" />
                    <text x={320} y={22} textAnchor="middle" fontFamily={SERIF} fontSize={34} fill={GOLD} opacity={k}>
                      {p.value}
                    </text>
                  </svg>
                  <span style={{ fontFamily: LINB, fontSize: 92, color: CREAM, width: 140, textAlign: "center" }}>{p.b}</span>
                </div>
              );
            })}
          </AbsoluteFill>
        </Frame>
      );
    }
    case "grid": {
      const R = spec.rows.length;
      const C = spec.cols.length;
      const cw = 190;
      const ch = 120;
      const gw = cw * (C + 1);
      const gh = ch * (R + 1);
      const draw = ramp(f, 4, dur * (spec.fill ? 0.25 : 0.7), easeOut);
      const fillAt = (spec.fillAt ?? 0.2) * dur;
      return (
        <AbsoluteFill style={{ backgroundColor: "#e9e2cf" }}>
          {/* graph paper */}
          <AbsoluteFill
            style={{
              backgroundImage:
                "linear-gradient(rgba(70,110,140,0.18) 1px, transparent 1px), linear-gradient(90deg, rgba(70,110,140,0.18) 1px, transparent 1px)",
              backgroundSize: "24px 24px",
            }}
          />
          <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 50%, rgba(60,40,20,0.45) 100%)" }} />
          <AbsoluteFill style={center}>
            <svg width={gw + 40} height={gh + 40} style={{ overflow: "visible" }}>
              <g transform="translate(20 20)">
                {Array.from({ length: R + 2 }).map((_, i) => (
                  <path key={`h${i}`} d={`M0 ${i * ch} H${gw * clamp01(draw * 1.3 - i * 0.05)}`} stroke="#2d3c4a" strokeWidth={i === 1 ? 3 : 1.6} />
                ))}
                {Array.from({ length: C + 2 }).map((_, i) => (
                  <path key={`v${i}`} d={`M${i * cw} 0 V${gh * clamp01(draw * 1.3 - i * 0.05)}`} stroke="#2d3c4a" strokeWidth={i === 1 ? 3 : 1.6} />
                ))}
                {spec.cols.map((c, i) => (
                  <text key={`c${i}`} x={(i + 1.5) * cw} y={ch * 0.66} textAnchor="middle" fontFamily={SERIF} fontSize={52} fill="#7a2a1a" opacity={ramp(f, 10 + i * 3, 20 + i * 3)}>
                    {c}
                  </text>
                ))}
                {spec.rows.map((r, i) => (
                  <text key={`r${i}`} x={cw / 2} y={(i + 1.66) * ch} textAnchor="middle" fontFamily={SERIF} fontSize={52} fill="#7a2a1a" opacity={ramp(f, 14 + i * 3, 24 + i * 3)}>
                    {r}
                  </text>
                ))}
                {spec.fill?.map((q, i) => {
                  const k = ramp(f, fillAt + i * 4, fillAt + i * 4 + 8, easeOut);
                  return (
                    <g key={`f${i}`} opacity={k} transform={`translate(${(q.c + 1.5) * cw} ${(q.r + 1.5) * ch}) scale(${0.7 + 0.3 * k})`}>
                      <text y={8} textAnchor="middle" fontFamily={LINB} fontSize={58} fill="#1f2a33">
                        {q.glyph}
                      </text>
                      <text y={48} textAnchor="middle" fontFamily={SERIF} fontSize={28} fill="#7a2a1a">
                        {q.value}
                      </text>
                    </g>
                  );
                })}
              </g>
            </svg>
            {spec.greek?.length ? (
              <div style={{ display: "flex", gap: 60, marginTop: 30 }}>
                {spec.greek.map((g, i) => (
                  <div key={g} style={{ ...reveal(f, dur * 0.55 + i * 8, 20), fontFamily: SERIF, fontStyle: "italic", fontSize: 48, color: "rgba(40,60,90,0.55)" }}>
                    {g}
                  </div>
                ))}
              </div>
            ) : null}
          </AbsoluteFill>
        </AbsoluteFill>
      );
    }
    case "options": {
      const n = spec.options.length;
      return (
        <Frame k={frameK}>
          <AbsoluteFill style={{ ...center, gap: 60 }}>
            {spec.glyphs ? <div style={{ ...reveal(f, 4), fontFamily: SERIF, fontSize: 40, color: GOLD, letterSpacing: "0.3em" }}>{spec.glyphs}</div> : null}
            {spec.title ? <div style={{ ...reveal(f, 4), fontFamily: SERIF, fontSize: 52, color: CREAM }}>{spec.title}</div> : null}
            <div style={{ display: "flex", gap: 120 }}>
              {spec.options.map((o, i) => {
                const k = ramp(f, dur * 0.15 + i * (dur * 0.12), dur * 0.15 + i * (dur * 0.12) + 14) * (1 - ramp(f, dur * 0.78, dur * 0.95));
                return (
                  <div key={o} style={{ opacity: 0.75 * k, fontFamily: SERIF, fontStyle: "italic", fontSize: 80, color: CREAM, transform: `translateY(${(1 - k) * 20}px)` }}>
                    {o}
                  </div>
                );
              })}
            </div>
            <div style={{ opacity: ramp(f, dur * 0.55, dur * 0.7) * (1 - ramp(f, dur * 0.85, dur)), fontFamily: SERIF, fontSize: 34, color: GOLD, letterSpacing: "0.25em" }}>{n > 0 ? "WE DO NOT KNOW" : ""}</div>
          </AbsoluteFill>
        </Frame>
      );
    }
    case "bars": {
      const n = spec.glyphs.length;
      return (
        <Frame k={frameK}>
          <AbsoluteFill style={{ ...center, gap: 30 }}>
            <svg width={n * 220} height={520} style={{ overflow: "visible" }}>
              {spec.glyphs.map((g, i) => {
                const k = ramp(f, 6 + i * 8, 20 + i * 8, easeOut);
                const v = spec.values[i] ?? 0.5;
                const wob = 0.12 * Math.sin(f / 9 + i);
                const bh = 260 * clamp01(v + wob) * k;
                const x = i * 220 + 110;
                return (
                  <g key={i}>
                    <rect x={x - 40} y={300 - bh} width={80} height={bh} fill={PALETTE.amber} opacity={0.75} />
                    <text x={x} y={440} textAnchor="middle" fontFamily={SERIF} fontSize={92} fill={CREAM} opacity={ramp(f, i * 4, i * 4 + 10)}>
                      {g}
                    </text>
                    {i < n - 1 ? (
                      <path d={`M${x + 60} 410 H${x + 60 + 100 * ramp(f, 14 + i * 8, 26 + i * 8)}`} stroke={GOLD} strokeWidth={3} markerEnd="url(#arr)" />
                    ) : null}
                  </g>
                );
              })}
              <defs>
                <marker id="arr" viewBox="0 0 10 10" refX={8} refY={5} markerWidth={6} markerHeight={6} orient="auto-start-reverse">
                  <path d="M0 0 L10 5 L0 10z" fill={GOLD} />
                </marker>
              </defs>
            </svg>
            {spec.caption ? <div style={{ ...reveal(f, dur * 0.4), fontFamily: SERIF, fontStyle: "italic", fontSize: 38, color: GOLD }}>{spec.caption}</div> : null}
          </AbsoluteFill>
        </Frame>
      );
    }
    case "scale": {
      const L = 1300;
      return (
        <Frame k={frameK}>
          <AbsoluteFill style={{ ...center, gap: 40 }}>
            <svg width={L + 300} height={360} style={{ overflow: "visible" }}>
              <g transform="translate(150 200)">
                {spec.band ? <rect x={spec.band[0] * L} y={-40} width={(spec.band[1] - spec.band[0]) * L} height={80} fill={PALETTE.green} opacity={0.3 * ramp(f, 10, 30)} /> : null}
                <path d={`M0 0 H${L * ramp(f, 2, 20, easeOut)}`} stroke={CREAM} strokeWidth={3} />
                <text x={0} y={80} textAnchor="middle" fontFamily={SERIF} fontSize={40} fill={CREAM} opacity={ramp(f, 8, 18)}>
                  {spec.left}
                </text>
                <text x={L} y={80} textAnchor="middle" fontFamily={SERIF} fontSize={40} fill={CREAM} opacity={ramp(f, 8, 18)}>
                  {spec.right}
                </text>
                {spec.markers.map((m, i) => {
                  const k = m.highlight ? ramp(f, dur * 0.35, dur * 0.75, easeOut) : 1;
                  const x = m.highlight ? L * (0.02 + (m.pos - 0.02) * k) : m.pos * L;
                  const o = m.highlight ? ramp(f, dur * 0.3, dur * 0.35) : ramp(f, 12 + i * 5, 22 + i * 5);
                  const up = i % 2 === 0;
                  return (
                    <g key={m.label} opacity={o} transform={`translate(${x} 0)`}>
                      <circle r={m.highlight ? 16 : 10} fill={m.highlight ? PALETTE.amber : GOLD} stroke={PALETTE.night} strokeWidth={2} />
                      <text y={up ? -36 : 56} textAnchor="middle" fontFamily={SERIF} fontSize={m.highlight ? 44 : 34} fill={m.highlight ? PALETTE.amber : CREAM} fontWeight={m.highlight ? 600 : 400}>
                        {m.label}
                      </text>
                    </g>
                  );
                })}
              </g>
            </svg>
            {spec.caption ? <div style={{ ...reveal(f, 10), fontFamily: SERIF, fontStyle: "italic", fontSize: 30, color: "rgba(239,227,198,0.65)" }}>{spec.caption}</div> : null}
          </AbsoluteFill>
        </Frame>
      );
    }
    case "links": {
      const step = (dur * 0.6) / Math.max(1, spec.pairs.length);
      return (
        <Frame k={frameK}>
          <AbsoluteFill style={{ ...center, gap: 70 }}>
            {spec.pairs.map((p, i) => {
              const k = ramp(f, 10 + i * step, 24 + i * step, easeOut);
              const gl = ramp(f, 24 + i * step, 36 + i * step);
              const word = (s: string, glow?: number[]) => (
                <span>
                  {Array.from(s).map((ch, j) => (
                    <span key={j} style={{ color: glow?.includes(j) && gl > 0 ? PALETTE.goldBright : CREAM, textShadow: glow?.includes(j) ? `0 0 ${20 * gl}px rgba(243,213,138,${gl})` : undefined }}>
                      {ch}
                    </span>
                  ))}
                </span>
              );
              return (
                <div key={i} style={{ display: "flex", alignItems: "center", gap: 30, fontFamily: SERIF, fontSize: 84, opacity: ramp(f, 4 + i * step, 12 + i * step) }}>
                  <div style={{ width: 420, textAlign: "right" }}>{word(p.from, p.glow)}</div>
                  <svg width={260} height={40}>
                    <path d={`M10 20 H${10 + 230 * k}`} stroke={GOLD} strokeWidth={3} />
                    <path d={`M${10 + 230 * k} 20 l-16 -10 M${10 + 230 * k} 20 l-16 10`} stroke={GOLD} strokeWidth={3} opacity={k} />
                  </svg>
                  <div style={{ width: 420, opacity: k }}>{word(p.to, p.glow)}</div>
                </div>
              );
            })}
            {spec.caption ? <div style={{ ...reveal(f, dur * 0.6), fontFamily: SERIF, fontStyle: "italic", fontSize: 34, color: GOLD }}>{spec.caption}</div> : null}
          </AbsoluteFill>
        </Frame>
      );
    }
    case "slots": {
      return (
        <Frame k={frameK}>
          <AbsoluteFill style={{ ...center, gap: 50 }}>
            <div style={{ display: "flex", gap: 34 }}>
              {Array.from({ length: spec.count }).map((_, i) => {
                const k = ramp(f, 8 + i * 9, 18 + i * 9, easeOut);
                return (
                  <div key={i} style={{ width: 150, height: 150, border: `3px solid ${GOLD}`, borderRadius: 8, background: `rgba(217,178,95,${0.28 * k})`, boxShadow: `0 0 ${30 * k}px rgba(217,178,95,${0.5 * k})`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SERIF, fontSize: 70, color: CREAM }}>
                    {spec.glyphs ? Array.from(spec.glyphs)[i] ?? "" : ""}
                  </div>
                );
              })}
            </div>
            <div style={{ ...reveal(f, spec.count * 9 + 10), fontFamily: DISPLAY, fontSize: 64, color: GOLD }}>{spec.label}</div>
          </AbsoluteFill>
        </Frame>
      );
    }
    case "morph": {
      const n = spec.stages.length;
      const seg = dur / n;
      const icons: Record<string, React.ReactNode> = {
        indus: <path d="M-60 -60 h120 v120 h-120z M-40 -40 h10 M-10 -40 v-8 M15 -40 h15 M-40 30 q20 -40 70 -30 M-30 30 v24 M25 20 v34" />,
        shield: <path d="M-60 -70 H60 V0 Q60 50 0 75 Q-60 50 -60 0Z M0 -70 V75 M-60 -10 H60" />,
        road: <path d="M0 -80 L80 0 L0 80 L-80 0Z M-20 30 V-10 Q-20 -25 0 -25 H20 M8 -38 L22 -25 L8 -12" />,
      };
      return (
        <Frame k={frameK}>
          <AbsoluteFill style={{ ...center }}>
            {spec.stages.map((s, i) => {
              const o = ramp(f, i * seg - 6, i * seg + 8) * (i === n - 1 ? 1 : 1 - ramp(f, (i + 1) * seg - 6, (i + 1) * seg + 8));
              const [kind, ...rest] = s.split(":");
              return (
                <AbsoluteFill key={s} style={{ ...center, gap: 40, opacity: o }}>
                  <svg width={360} height={360} viewBox="-120 -120 240 240">
                    <g fill="none" stroke={GOLD} strokeWidth={5} strokeLinejoin="round" strokeLinecap="round">
                      {icons[kind] ?? icons.indus}
                    </g>
                  </svg>
                  <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 54, color: CREAM }}>{rest.join(":")}</div>
                </AbsoluteFill>
              );
            })}
          </AbsoluteFill>
        </Frame>
      );
    }
    case "imagepair": {
      const kl = ramp(f, 0, 18, easeOut);
      const kr = ramp(f, 8, 26, easeOut);
      return (
        <Frame k={frameK}>
          <AbsoluteFill style={{ ...center, flexDirection: "row", gap: 70 }}>
            {[
              [spec.left, spec.leftLabel, kl, -1],
              [spec.right, spec.rightLabel, kr, 1],
            ].map(([img, label, k, dir], i) => (
              <div key={i} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 26, opacity: k as number, transform: `translateX(${(1 - (k as number)) * 200 * (dir as number)}px)` }}>
                <div style={{ border: `2px solid ${GOLD}`, padding: 8 }}>
                  <ArtefactThumb img={img as never} w={760} h={560} base={base} frame={f} />
                </div>
                <div style={{ fontFamily: DISPLAY, fontSize: 52, color: GOLD }}>{label as string}</div>
              </div>
            ))}
          </AbsoluteFill>
        </Frame>
      );
    }
    case "syllables": {
      const font = spec.script === "linb" ? LINB : LINA;
      const glyphs = spec.glyphs ? Array.from(spec.glyphs) : [];
      const step = (dur * 0.6) / Math.max(1, spec.syllables.length);
      return (
        <Frame k={frameK}>
          <AbsoluteFill style={{ ...center, gap: 30 }}>
            {spec.image ? <ArtefactThumb img={spec.image} w={1100} h={430} base={base} frame={f} /> : null}
            <div style={{ display: "flex", gap: 40 }}>
              {spec.syllables.map((s, i) => {
                const k = ramp(f, 10 + i * step, 18 + i * step, easeOut);
                return (
                  <div key={i} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
                    {glyphs[i] ? <div style={{ fontFamily: font, fontSize: 86, color: CREAM }}>{glyphs[i]}</div> : null}
                    <div style={{ opacity: k, transform: `scale(${0.6 + 0.4 * k})`, fontFamily: SERIF, fontSize: 48, color: GOLD }}>{s}</div>
                  </div>
                );
              })}
            </div>
          </AbsoluteFill>
        </Frame>
      );
    }
    case "journal": {
      const snap = (at: number) => {
        const k = ramp(f, at, at + 5);
        return { opacity: k, transform: `scale(${1.15 - 0.15 * k})` } as React.CSSProperties;
      };
      return (
        <Frame k={frameK}>
          <AbsoluteFill style={{ ...center, gap: 24 }}>
            <div style={{ ...snap(6), fontFamily: SERIF, fontWeight: 600, fontSize: 170, color: CREAM, letterSpacing: "0.02em" }}>{spec.journal}</div>
            <div style={{ ...snap(16), fontFamily: DISPLAY, fontSize: 64, color: GOLD }}>{spec.year}</div>
            {spec.title ? <div style={{ ...snap(26), fontFamily: SERIF, fontStyle: "italic", fontSize: 40, color: CREAM, maxWidth: 1300, textAlign: "center" }}>{spec.title}</div> : null}
            {spec.authors ? <div style={{ ...snap(34), fontFamily: SERIF, fontSize: 34, color: "rgba(239,227,198,0.75)" }}>{spec.authors}</div> : null}
          </AbsoluteFill>
        </Frame>
      );
    }
    case "endscreen": {
      return (
        <AbsoluteFill style={{ backgroundColor: PALETTE.night }}>
          <Img src={staticFile("epic/parchment.jpg")} style={{ position: "absolute", width: W, height: H, objectFit: "cover", filter: "brightness(0.55) sepia(0.3)" }} />
          <AbsoluteFill style={{ ...center, gap: 50 }}>
            <div style={{ display: "flex", gap: 80 }}>
              {spec.tiles.map((t, i) => {
                const k = ramp(f, 6 + i * 8, 24 + i * 8, easeOut);
                return (
                  <div key={t} style={{ width: 640, height: 360, border: `3px solid ${GOLD}`, background: "rgba(18,13,8,0.85)", display: "flex", alignItems: "center", justifyContent: "center", padding: 30, opacity: k, transform: `translateY(${(1 - k) * 80}px)` }}>
                    <div style={{ fontFamily: DISPLAY, fontSize: 46, color: CREAM, textAlign: "center", lineHeight: 1.2 }}>{t}</div>
                  </div>
                );
              })}
            </div>
            <div style={{ ...reveal(f, 30), display: "flex", alignItems: "center", gap: 30 }}>
              <div style={{ width: 130, height: 130, borderRadius: "50%", border: `3px solid ${GOLD}`, background: PALETTE.night, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: DISPLAY, fontSize: 44, color: GOLD }}>HU</div>
              <div style={{ fontFamily: DISPLAY, fontSize: 56, color: CREAM }}>{spec.channel}</div>
            </div>
          </AbsoluteFill>
        </AbsoluteFill>
      );
    }
  }
  return null;
};

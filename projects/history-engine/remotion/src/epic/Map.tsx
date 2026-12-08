import React, { useMemo } from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { geoMercator, geoPath } from "d3-geo";
import type { Feature, FeatureCollection, Geometry } from "geojson";
import { useGeo } from "./geo";
import { MapIcon } from "./Icons";
import type { CameraKey, LonLat, MapLayer, MapSpec } from "./types";
import { clamp01, easeOut, hashStr, keyed, lerp, PALETTE, ramp, rand, SERIF, DISPLAY } from "./util";

type XY = [number, number];

const LAND_CLIP = "epic-land-clip";

function camAt(keys: CameraKey[], t: number): CameraKey {
  return keyed(keys, t, (a, b, k) => ({
    t: 0,
    center: [lerp(a.center[0], b.center[0], k), lerp(a.center[1], b.center[1], k)] as LonLat,
    // zoom in log space so pull-outs feel even
    span: Math.exp(lerp(Math.log(a.span), Math.log(b.span), k)),
  }));
}

/** Sample a smooth path through projected points; returns points and cumulative lengths. */
function samplePath(pts: XY[], curve: number): { p: XY[]; cum: number[] } {
  const out: XY[] = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const [x0, y0] = pts[i];
    const [x1, y1] = pts[i + 1];
    const mx = (x0 + x1) / 2;
    const my = (y0 + y1) / 2;
    const dx = x1 - x0;
    const dy = y1 - y0;
    const len = Math.hypot(dx, dy) || 1;
    // control point offset perpendicular to the segment (negative = bulge "up")
    const cx = mx + (-dy / len) * curve * len;
    const cy = my + (dx / len) * curve * len;
    const n = 48;
    for (let j = i === 0 ? 0 : 1; j <= n; j++) {
      const t = j / n;
      const a = (1 - t) * (1 - t);
      const b = 2 * (1 - t) * t;
      const c = t * t;
      out.push([a * x0 + b * cx + c * x1, a * y0 + b * cy + c * y1]);
    }
  }
  const cum = [0];
  for (let i = 1; i < out.length; i++) cum.push(cum[i - 1] + Math.hypot(out[i][0] - out[i - 1][0], out[i][1] - out[i - 1][1]));
  return { p: out, cum };
}

function partial(s: { p: XY[]; cum: number[] }, prog: number): { d: string; tip: XY; angle: number } {
  const total = s.cum[s.cum.length - 1] || 1;
  const target = total * clamp01(prog);
  const pts: XY[] = [s.p[0]];
  let i = 1;
  for (; i < s.p.length && s.cum[i] <= target; i++) pts.push(s.p[i]);
  if (i < s.p.length) {
    const seg = s.cum[i] - s.cum[i - 1] || 1;
    const k = (target - s.cum[i - 1]) / seg;
    pts.push([lerp(s.p[i - 1][0], s.p[i][0], k), lerp(s.p[i - 1][1], s.p[i][1], k)]);
  }
  const tip = pts[pts.length - 1];
  const prev = pts.length > 1 ? pts[pts.length - 2] : tip;
  const angle = (Math.atan2(tip[1] - prev[1], tip[0] - prev[0]) * 180) / Math.PI;
  return { d: "M" + pts.map((q) => `${q[0].toFixed(1)},${q[1].toFixed(1)}`).join("L"), tip, angle };
}

const Label: React.FC<{
  x: number;
  y: number;
  text: string;
  o: number;
  size?: number;
  color?: string;
  style?: "site" | "region" | "sea" | "gold";
  glow?: number;
}> = ({ x, y, text, o, size, color, style = "site", glow = 0 }) => {
  if (o <= 0.001) return null;
  const isRegion = style === "region";
  const isSea = style === "sea";
  const fs = size ?? (isRegion ? 40 : isSea ? 30 : 30);
  const fill = style === "gold" ? PALETTE.gold : color ?? (isSea ? "#3d5a5a" : PALETTE.ink);
  // "ink on": letters tighten and blur sharpens as the label appears
  const spacing = (isRegion ? 0.32 : isSea ? 0.22 : 0.04) + (1 - o) * 0.25;
  return (
    <text
      x={x}
      y={y}
      textAnchor="middle"
      fontFamily={isRegion || isSea ? DISPLAY : SERIF}
      fontStyle={isSea ? "italic" : undefined}
      fontSize={fs}
      fontWeight={isRegion ? 600 : 500}
      letterSpacing={`${spacing}em`}
      fill={fill}
      opacity={o * (isSea ? 0.8 : 1)}
      stroke="#f1e2bd"
      strokeOpacity={0.85}
      strokeWidth={isSea ? 0 : 6}
      paintOrder="stroke"
      style={{
        filter: glow > 0 ? `drop-shadow(0 0 ${8 + glow * 10}px rgba(243,213,138,${0.9 * glow}))` : (o < 1 ? `blur(${(1 - o) * 3}px)` : undefined),
      }}
    >
      {text}
    </text>
  );
};

export const EpicMap: React.FC<{ spec: MapSpec; dur: number }> = ({ spec, dur }) => {
  const frame = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const geo = useGeo();
  const t = clamp01(frame / Math.max(1, dur - 1));
  const cam = camAt(spec.camera, t);
  const F = (x: number | undefined, d = 0) => (x ?? d) * dur;

  const projection = useMemo(() => geoMercator(), []);
  projection
    .center(cam.center)
    .scale((W * 180) / (Math.PI * cam.span))
    .translate([W / 2, H / 2])
    .clipExtent([
      [-80, -80],
      [W + 80, H + 80],
    ]);
  const path = geoPath(projection);
  const P = (ll: LonLat): XY => (projection(ll) as XY) ?? [-9999, -9999];

  const landFC = geo ? ((cam.span < 14 && geo.landHi) || geo.land) : null;
  const landD = landFC ? path(landFC as FeatureCollection) ?? "" : "";
  const lakesD = geo ? path(geo.lakes as FeatureCollection) ?? "" : "";
  const riverDetail = spec.rivers ?? 1;
  const riverRank = cam.span < 12 ? 9 : cam.span < 30 ? 6 : 4;
  const riversD = useMemo(() => {
    if (!geo || riverDetail <= 0) return "";
    const feats = (geo.rivers.features as Feature<Geometry, { scalerank?: number }>[]).filter(
      (f) => (f.properties?.scalerank ?? 10) <= riverRank,
    );
    return path({ type: "FeatureCollection", features: feats } as FeatureCollection) ?? "";
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [geo, riverRank, cam.center[0], cam.center[1], cam.span, riverDetail]);

  // ripple rings (screen-space so they stay the same width at every zoom)
  const ripples = [
    { w: 44, c: "rgba(52,74,74,0.16)" },
    { w: 40, c: "#93aaa3" },
    { w: 30, c: "rgba(52,74,74,0.20)" },
    { w: 26, c: "#97ada6" },
    { w: 17, c: "rgba(52,74,74,0.26)" },
    { w: 13, c: "#9db2aa" },
  ];

  const layers = spec.layers.map((L, i) => renderLayer(L, i));

  function renderLayer(L: MapLayer, i: number): React.ReactNode {
    const key = `${L.type}-${i}`;
    switch (L.type) {
      case "label": {
        const o = ramp(frame, F(L.t), F(L.t) + 14, easeOut);
        const [x, y] = P(L.at);
        return <Label key={key} x={x + (L.dx ?? 0)} y={y + (L.dy ?? 0)} text={L.text} o={o} size={L.size} color={L.color} style={L.style} glow={L.style === "gold" ? o * (0.6 + 0.4 * Math.sin(frame / 7)) : 0} />;
      }
      case "pin": {
        const t0 = F(L.t);
        const k = ramp(frame, t0, t0 + 12, easeOut);
        const fadeK = L.fade !== undefined ? 1 - ramp(frame, F(L.fade), F(L.fade) + 10) : 1;
        if (k <= 0) return null;
        const [x, y] = P(L.at);
        const drop = (1 - k) * -40;
        const col = L.color ?? PALETTE.red;
        return (
          <g key={key} opacity={k * fadeK}>
            <ellipse cx={x} cy={y + 2} rx={9 * k} ry={3.5 * k} fill="rgba(40,25,10,0.35)" />
            <g transform={`translate(${x} ${y + drop})`}>
              <path d="M0 0 C-4 -10 -13 -16 -13 -26 A13 13 0 1 1 13 -26 C13 -16 4 -10 0 0Z" fill={col} stroke={PALETTE.ink} strokeWidth={2} />
              <circle cx={0} cy={-26} r={4.5} fill="#f1e2bd" />
            </g>
            {L.text ? <Label x={x + (L.dx ?? 0)} y={y - 50 + (L.dy ?? 0)} text={L.text} o={ramp(frame, t0 + 6, t0 + 22, easeOut)} /> : null}
          </g>
        );
      }
      case "dots": {
        const t0 = F(L.t);
        const stag = (L.stagger ?? 0.06) * dur;
        const greyAt = L.grey !== undefined ? F(L.grey) : null;
        return (
          <g key={key}>
            {L.points.map((p, j) => {
              const s = t0 + j * stag;
              const k = ramp(frame, s, s + 9, easeOut);
              if (k <= 0) return null;
              let [x, y] = P(p.at);
              if (L.slideTo && j % 2 === 0) {
                const sk = ramp(frame, F(L.slideAt, 0.5), F(L.slideAt, 0.5) + dur * 0.3);
                const [tx, ty] = P(L.slideTo);
                x = lerp(x, tx, sk);
                y = lerp(y, ty, sk);
              }
              const g = greyAt !== null ? ramp(frame, greyAt + j * stag, greyAt + j * stag + 12) : 0;
              const col = L.color ?? PALETTE.amber;
              const pop = 1 + 0.5 * Math.sin(Math.PI * clamp01((frame - s) / 9));
              return (
                <g key={j}>
                  <circle cx={x} cy={y} r={14 * k * (1 - g)} fill={col} opacity={0.25 * (1 - g)} />
                  <circle cx={x} cy={y} r={7 * k * pop} fill={g > 0 ? `rgb(${lerp(217, 120, g)},${lerp(138, 112, g)},${lerp(43, 100, g)})` : col} stroke={PALETTE.ink} strokeWidth={1.6} />
                  {p.text && L.labels !== false ? <Label x={x + (p.dx ?? 0)} y={y - 18 + (p.dy ?? 0)} text={p.text} o={k * (1 - 0.5 * g)} size={26} /> : null}
                </g>
              );
            })}
          </g>
        );
      }
      case "route": {
        const t0 = F(L.t);
        const t1 = F(L.t1, (L.t ?? 0) + 0.45);
        const prog = ramp(frame, t0, t1);
        if (prog <= 0) return null;
        const fade = L.fadeAt !== undefined ? 1 - ramp(frame, F(L.fadeAt), F(L.fadeAt) + 14) : 1;
        const s = samplePath(L.path.map(P), L.curve ?? 0.18);
        const { d, tip, angle } = partial(s, prog);
        const col = L.color ?? PALETTE.red;
        const w = L.width ?? 4;
        const mid = partial(s, 0.5).tip;
        return (
          <g key={key} opacity={fade}>
            <path d={d} fill="none" stroke="rgba(241,226,189,0.7)" strokeWidth={w + 4} strokeLinecap="round" strokeDasharray={L.dashed ? "14 10" : undefined} />
            <path d={d} fill="none" stroke={col} strokeWidth={w} strokeLinecap="round" strokeDasharray={L.dashed ? "14 10" : undefined} />
            {L.arrow !== false && prog > 0.02 && !L.traveller ? (
              <path d="M0 0 L-20 -10 L-15 0 L-20 10Z" fill={col} stroke={PALETTE.ink} strokeWidth={1.2} transform={`translate(${tip[0]} ${tip[1]}) rotate(${angle})`} />
            ) : null}
            {L.traveller ? (
              <g transform={`translate(${tip[0]} ${tip[1]})`} opacity={prog < 1 ? 1 : 1 - ramp(frame, t1, t1 + 10)}>
                <MapIcon icon={L.traveller} size={42} frame={frame} />
              </g>
            ) : null}
            {L.label ? <Label x={mid[0]} y={mid[1] - 22} text={L.label} o={ramp(frame, t0 + (t1 - t0) * 0.5, t1)} size={30} color={col} /> : null}
            {L.endText ? (
              <g transform={`translate(${tip[0] + 26} ${tip[1] - 8})`} opacity={ramp(frame, t1, t1 + 10)}>
                <MapIcon icon="question" size={40} />
              </g>
            ) : null}
          </g>
        );
      }
      case "territory": {
        const t0 = F(L.t);
        const t1 = F(L.t1, (L.t ?? 0) + 0.4);
        const k = ramp(frame, t0, t1, easeOut);
        if (k <= 0) return null;
        const pts = L.polygon.map(P);
        const d = "M" + pts.map((q) => `${q[0].toFixed(1)},${q[1].toFixed(1)}`).join("L") + "Z";
        const c = L.growFrom ? P(L.growFrom) : [pts.reduce((a, q) => a + q[0], 0) / pts.length, pts.reduce((a, q) => a + q[1], 0) / pts.length];
        const r = k * Math.max(W, H) * 1.2;
        const id = `terr-${i}-${hashStr(key)}`;
        const col = L.color ?? PALETTE.green;
        const cx = pts.reduce((a, q) => a + q[0], 0) / pts.length;
        const cy = pts.reduce((a, q) => a + q[1], 0) / pts.length;
        return (
          <g key={key}>
            <clipPath id={id}>
              <circle cx={c[0]} cy={c[1]} r={r} />
            </clipPath>
            <g clipPath={`url(#${id})`}>
              <g clipPath={L.clipLand !== false ? `url(#${LAND_CLIP})` : undefined}>
                <path d={d} fill={col} opacity={L.opacity ?? 0.42} />
                <path d={d} fill="none" stroke={col} strokeWidth={4} strokeDasharray="2 7" strokeLinecap="round" opacity={0.9} />
              </g>
            </g>
            {L.label ? <Label x={cx} y={cy} text={L.label} o={ramp(frame, t1 - 6, t1 + 10, easeOut)} style="region" size={34} color="#2f4a26" /> : null}
          </g>
        );
      }
      case "glow": {
        const t0 = F(L.t);
        const k = ramp(frame, t0, t0 + 18, easeOut);
        if (k <= 0) return null;
        const [x, y] = P(L.at);
        const pulse = L.pulse ? 0.85 + 0.15 * Math.sin(frame / 6) : 1;
        const flick = L.flicker ? 0.6 + 0.4 * rand(Math.floor(frame / 3) + i) : 1;
        const dim = L.dim !== undefined ? 1 - 0.75 * ramp(frame, F(L.dim), F(L.dim) + 20) : 1;
        const r = (L.radius ?? 90) * pulse;
        const col = L.color ?? PALETTE.amber;
        const gid = `glow-${i}`;
        return (
          <g key={key} opacity={k * flick * dim} style={{ mixBlendMode: "screen" }}>
            <radialGradient id={gid}>
              <stop offset="0" stopColor={col} stopOpacity={0.95} />
              <stop offset="0.45" stopColor={col} stopOpacity={0.45} />
              <stop offset="1" stopColor={col} stopOpacity={0} />
            </radialGradient>
            <circle cx={x} cy={y} r={r} fill={`url(#${gid})`} />
          </g>
        );
      }
      case "icon": {
        const t0 = F(L.t);
        const n = L.stack ?? 1;
        const [x, y] = P(L.at);
        return (
          <g key={key}>
            {Array.from({ length: n }).map((_, j) => {
              const s = t0 + j * 5;
              const k = ramp(frame, s, s + 10, easeOut);
              if (k <= 0) return null;
              const spin = L.spin ? Math.sin(ramp(frame, t0, t0 + dur * 0.35) * Math.PI) * 180 : 0;
              const dx = n > 1 ? (rand(j + 3) - 0.5) * 14 : 0;
              return (
                <g key={j} transform={`translate(${x + dx} ${y - j * 9 - (1 - k) * 30}) rotate(${spin + (n > 1 ? (rand(j) - 0.5) * 20 : 0)})`} opacity={k}>
                  <MapIcon icon={L.icon} size={L.size ?? 52} frame={frame} />
                </g>
              );
            })}
          </g>
        );
      }
      case "fires": {
        const t0 = F(L.t);
        const stag = (L.stagger ?? 0.08) * dur;
        return (
          <g key={key}>
            {L.points.map((p, j) => {
              const s = t0 + j * stag;
              const k = ramp(frame, s, s + 8, easeOut);
              if (k <= 0) return null;
              const [x, y] = P(p);
              return (
                <g key={j} transform={`translate(${x} ${y - 10}) scale(${k})`}>
                  <circle r={34} fill="rgba(230,110,30,0.28)" />
                  <MapIcon icon="fire" size={46} frame={frame + j * 7} />
                </g>
              );
            })}
          </g>
        );
      }
      case "darken": {
        const k = ramp(frame, F(L.t), F(L.t1, (L.t ?? 0) + 0.35));
        if (k <= 0) return null;
        const mid = `dark-${i}`;
        const [kx, ky] = L.keep ? P(L.keep) : [-9999, -9999];
        return (
          <g key={key}>
            <mask id={mid}>
              <rect x={0} y={0} width={W} height={H} fill="white" />
              {L.keep ? (
                <>
                  <radialGradient id={`${mid}-g`}>
                    <stop offset="0.55" stopColor="black" />
                    <stop offset="1" stopColor="white" />
                  </radialGradient>
                  <circle cx={kx} cy={ky} r={L.keepRadius ?? 140} fill={`url(#${mid}-g)`} />
                </>
              ) : null}
            </mask>
            <rect x={0} y={0} width={W} height={H} fill="#0d0905" opacity={k * (L.amount ?? 0.72)} mask={`url(#${mid})`} />
          </g>
        );
      }
    }
    return null;
  }

  return (
    <AbsoluteFill style={{ backgroundColor: "#9bb0a8" }}>
      <Img src={staticFile("epic/sea.jpg")} style={{ position: "absolute", width: W, height: H, objectFit: "cover" }} />
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <pattern id="parch" patternUnits="userSpaceOnUse" width={W} height={H}>
            <image href={staticFile("epic/parchment.jpg")} width={W} height={H} preserveAspectRatio="xMidYMid slice" />
          </pattern>
          <clipPath id={LAND_CLIP}>
            <path d={landD} />
          </clipPath>
        </defs>
        {ripples.map((r, j) => (
          <path key={j} d={landD} fill="none" stroke={r.c} strokeWidth={r.w} strokeLinejoin="round" />
        ))}
        <path d={landD} fill="url(#parch)" stroke={PALETTE.ink} strokeWidth={1.8} strokeLinejoin="round" />
        {/* inner shading along the coast */}
        <path d={landD} fill="none" stroke="rgba(120,85,45,0.22)" strokeWidth={10} clipPath={`url(#${LAND_CLIP})`} />
        <path d={lakesD} fill="#9db2aa" stroke={PALETTE.ink} strokeWidth={1} />
        {riversD ? <path d={riversD} fill="none" stroke="#5f8399" strokeWidth={1.6} opacity={0.8 * riverDetail} strokeLinecap="round" /> : null}
        {layers}
        {/* thin double ink frame */}
        <rect x={22} y={22} width={W - 44} height={H - 44} fill="none" stroke={PALETTE.ink} strokeWidth={2} opacity={0.75} />
        <rect x={30} y={30} width={W - 60} height={H - 60} fill="none" stroke={PALETTE.ink} strokeWidth={0.8} opacity={0.6} />
      </svg>
      {/* soft paper vignette */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(60,35,10,0.35) 100%)", mixBlendMode: "multiply" }} />
    </AbsoluteFill>
  );
};

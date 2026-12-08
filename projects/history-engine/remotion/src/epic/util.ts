import { Easing, interpolate } from "remotion";

export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));

/** Smooth 0..1 ramp between frame a and b (ease in-out). */
export const ramp = (f: number, a: number, b: number, ease: (t: number) => number = Easing.inOut(Easing.cubic)) =>
  b <= a ? (f >= a ? 1 : 0) : ease(clamp01((f - a) / (b - a)));

export const easeOut = Easing.out(Easing.cubic);
export const easeInOut = Easing.inOut(Easing.cubic);
export const easeOutExpo = Easing.out(Easing.exp);

export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/** Deterministic pseudo random from an integer / string seed. */
export const rand = (seed: number) => {
  const x = Math.sin(seed * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
};
export const hashStr = (s: string) => {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return Math.abs(h);
};

/** Interpolate a value along fractional keys t 0..1 using a smooth ease between keys. */
export function keyed<T extends { t: number }>(keys: T[], t: number, mix: (a: T, b: T, k: number) => T): T {
  if (keys.length === 0) throw new Error("no keys");
  if (t <= keys[0].t) return keys[0];
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i];
    const b = keys[i + 1];
    if (t <= b.t) {
      const k = easeInOut(clamp01((t - a.t) / Math.max(1e-6, b.t - a.t)));
      return mix(a, b, k);
    }
  }
  return keys[keys.length - 1];
}

export const fadeInOut = (f: number, dur: number, inF = 10, outF = 10) =>
  interpolate(f, [0, inF, Math.max(inF + 1, dur - outF), Math.max(inF + 2, dur)], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

export const PALETTE = {
  ink: "#3b2a1a",
  inkSoft: "rgba(59,42,26,0.75)",
  gold: "#d9b25f",
  goldBright: "#f3d58a",
  amber: "#d98a2b",
  green: "#5f8f4e",
  blue: "#3f6f9a",
  red: "#a3352a",
  cream: "#efe3c6",
  sea: "#8fa7a0",
  night: "#120d08",
};

export const SERIF = "'EB Garamond', 'Cormorant Garamond', Georgia, serif";
export const DISPLAY = "'Cinzel', 'EB Garamond', serif";
export const FELL = "'IM Fell English', 'EB Garamond', serif";
export const LINB = "'Noto Sans Linear B', sans-serif";
export const LINA = "'Noto Sans Linear A', sans-serif";

// Minimal stand-in for "remotion" so EpicDoc can be rendered to a string in Node (no browser).
import React, { createContext, useContext } from "react";
export { Easing, interpolate, spring, interpolateColors, random } from "../../node_modules/remotion/dist/esm/index.mjs";

const FrameCtx = createContext(0);
export const FrameProvider = FrameCtx.Provider;
export const useCurrentFrame = () => useContext(FrameCtx);
export const useVideoConfig = () => ({ fps: 30, width: 1920, height: 1080, durationInFrames: 99999, id: "EpicDoc", defaultProps: {}, props: {} });
export const delayRender = (_l?: string) => 1;
export const continueRender = (_h: number) => {};
export const cancelRender = (e: unknown) => { throw e; };
export const staticFile = (p: string) => `/public/${p}`;
export const Img: React.FC<React.ImgHTMLAttributes<HTMLImageElement>> = (p) => <img {...p} />;
export const AbsoluteFill: React.FC<React.HTMLAttributes<HTMLDivElement>> = ({ style, ...p }) => (
  <div {...p} style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", ...style }} />
);
export const Sequence: React.FC<{ from?: number; durationInFrames?: number; children?: React.ReactNode; name?: string; layout?: string; premountFor?: number }> = ({
  from = 0,
  durationInFrames = Infinity,
  children,
}) => {
  const f = useContext(FrameCtx);
  if (f < from || f >= from + durationInFrames) return null;
  return <FrameCtx.Provider value={f - from}>{children}</FrameCtx.Provider>;
};
export const Audio: React.FC = () => null;

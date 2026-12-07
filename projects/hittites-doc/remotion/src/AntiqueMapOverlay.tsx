import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

interface AntiqueMapOverlayProps {
  mapType: string;
  durationInFrames: number;
}

const MAP_CONFIG: Record<
  string,
  {
    title: string;
    subtitle: string;
    path?: string;
    color: string;
    dots?: Array<{ x: number; y: number; label?: string }>;
    arrows?: Array<{ d: string; dashed?: boolean; fadeOut?: boolean }>;
    outlineJoin?: string;
  }
> = {
  near_east_1800s: {
    title: "The Near East",
    subtitle: "19th-Century Maps (No Hittite Empire Marked)",
    color: "rgba(212, 168, 83, 0.15)",
    dots: [
      { x: 180, y: 120, label: "Anatolia" },
      { x: 265, y: 210, label: "Syria" },
      { x: 350, y: 255, label: "Babylon" },
      { x: 185, y: 360, label: "Egypt" },
    ],
  },
  anatolia_syria_dots_1880: {
    title: "Forgotten Remains Linked",
    subtitle: "Archibald Sayce, 1880",
    color: "rgba(196, 130, 52, 0.35)",
    dots: [
      { x: 170, y: 118, label: "Boğazköy" },
      { x: 225, y: 145 },
      { x: 245, y: 172, label: "Carchemish" },
      { x: 255, y: 205 },
      { x: 145, y: 142 },
    ],
    outlineJoin: "M 135 108 L 210 100 L 258 148 L 270 218 L 220 220 L 145 162 Z",
  },
  hatti_1650_1595: {
    title: "Rise of Hatti",
    subtitle: "c. 1650 – 1595 BCE",
    color: "rgba(184, 92, 56, 0.45)",
    path: "M 140 105 L 215 98 L 235 148 L 165 158 Z",
    dots: [
      { x: 175, y: 120, label: "Hattusa" },
      { x: 355, y: 262, label: "Babylon (1595 BCE)" },
    ],
    arrows: [{ d: "M 185 130 Q 285 175 352 256" }],
  },
  hittite_height_1350: {
    title: "The Hittite Empire",
    subtitle: "Suppiluliuma I, c. 1350 BCE",
    color: "rgba(184, 84, 48, 0.46)",
    path: "M 122 102 L 235 96 L 275 155 L 268 232 L 222 225 L 185 172 L 122 155 Z",
    dots: [
      { x: 175, y: 120, label: "Hattusa" },
      { x: 248, y: 185, label: "Northern Syria" },
      { x: 185, y: 360, label: "Egypt" },
    ],
  },
  kadesh_1274: {
    title: "Campaign of Kadesh",
    subtitle: "1274 BCE",
    color: "rgba(196, 120, 52, 0.42)",
    path: "M 135 102 L 240 98 L 265 168 L 252 232 L 228 228 L 195 168 L 132 155 Z",
    dots: [
      { x: 248, y: 222, label: "Kadesh (Orontes)" },
      { x: 185, y: 360, label: "Egypt" },
    ],
    arrows: [{ d: "M 190 348 Q 222 285 245 228" }],
  },
  collapse_1200: {
    title: "Late Bronze Age Collapse",
    subtitle: "c. 1200 BCE",
    color: "rgba(150, 96, 62, 0.32)",
    path: "M 135 102 L 235 98 L 255 175 L 215 190 L 145 155 Z",
    dots: [
      { x: 175, y: 120, label: "Hattusa" },
      { x: 230, y: 195, label: "Ugarit" },
    ],
    arrows: [
      { d: "M 110 215 Q 175 210 228 198", dashed: true, fadeOut: true },
      { d: "M 188 335 Q 210 265 230 202", dashed: true, fadeOut: true },
    ],
  },
};

export const AntiqueMapOverlay: React.FC<AntiqueMapOverlayProps> = ({
  mapType,
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const config = MAP_CONFIG[mapType];
  if (!config) return null;

  const displayFrames = Math.min(durationInFrames, Math.round(9.0 * fps));
  if (frame > displayFrames) return null;

  const fadeIn = interpolate(frame, [0, 18], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(frame, [displayFrames - 22, displayFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const opacity = Math.min(fadeIn, fadeOut);

  const reveal = spring({
    frame: Math.max(0, frame - 6),
    fps,
    config: { damping: 24, stiffness: 60 },
  });

  return (
    <div
      style={{
        position: "absolute",
        top: 64,
        right: 64,
        width: 530,
        height: 490,
        borderRadius: 10,
        background: "radial-gradient(circle at center, rgba(242, 226, 192, 0.94), rgba(212, 182, 132, 0.92))",
        border: "2px solid rgba(120, 84, 40, 0.7)",
        boxShadow: "0 24px 60px rgba(0, 0, 0, 0.65), inset 0 0 38px rgba(102, 66, 26, 0.25)",
        padding: 18,
        opacity,
        transform: `translateY(${interpolate(reveal, [0, 1], [16, 0])}px)`,
        pointerEvents: "none",
      }}
    >
      <div style={{ textAlign: "center", marginBottom: 6 }}>
        <div
          style={{
            fontFamily: "Georgia, 'Times New Roman', serif",
            fontSize: 22,
            fontWeight: 700,
            color: "#3d2610",
          }}
        >
          {config.title}
        </div>
        <div
          style={{
            fontFamily: "Georgia, 'Times New Roman', serif",
            fontSize: 14,
            color: "#6b4722",
            fontStyle: "italic",
          }}
        >
          {config.subtitle}
        </div>
      </div>

      <svg viewBox="60 55 360 350" style={{ width: "100%", height: "85%" }}>
        {/* Grid */}
        <g stroke="rgba(110, 74, 34, 0.16)" strokeWidth="1" strokeDasharray="4 4">
          <line x1="60" y1="140" x2="420" y2="140" />
          <line x1="60" y1="230" x2="420" y2="230" />
          <line x1="60" y1="320" x2="420" y2="320" />
          <line x1="150" y1="55" x2="150" y2="405" />
          <line x1="250" y1="55" x2="250" y2="405" />
          <line x1="350" y1="55" x2="350" y2="405" />
        </g>

        {/* Anatolia, Levant, Egypt & Mesopotamia schematic landmass */}
        <path
          d="M 85 95 L 255 88 L 315 115 L 405 165 L 410 310 L 340 285 L 265 255 L 235 285 L 222 385 L 145 385 L 155 315 L 215 285 L 228 225 L 225 170 L 115 165 L 85 135 Z"
          fill="rgba(236, 218, 178, 0.58)"
          stroke="#5c3b1a"
          strokeWidth="2"
        />

        {/* Euphrates & Nile */}
        <path d="M 245 125 Q 305 185 372 275" fill="none" stroke="rgba(68, 108, 130, 0.5)" strokeWidth="1.6" />
        <path d="M 185 305 L 185 385" fill="none" stroke="rgba(68, 108, 130, 0.5)" strokeWidth="1.8" />

        {/* Territory */}
        {config.path && (
          <path
            d={config.path}
            fill={config.color}
            stroke="#8a2e1b"
            strokeWidth="2.2"
            opacity={reveal}
          />
        )}

        {config.outlineJoin && (
          <path
            d={config.outlineJoin}
            fill={config.color}
            stroke="#8a2e1b"
            strokeWidth="2.2"
            strokeDasharray="600"
            strokeDashoffset={interpolate(frame, [25, 95], [600, 0], { extrapolateRight: "clamp" })}
          />
        )}

        {config.arrows?.map((arr, idx) => {
          const arrowOpacity = arr.fadeOut
            ? interpolate(frame, [15, 70, 140], [0.9, 0.9, 0.1], { extrapolateRight: "clamp" })
            : interpolate(frame, [15, 55], [0, 0.9], { extrapolateRight: "clamp" });
          return (
            <path
              key={idx}
              d={arr.d}
              fill="none"
              stroke="#8a2e1b"
              strokeWidth="2.5"
              strokeDasharray={arr.dashed ? "6 4" : "240"}
              strokeDashoffset={arr.dashed ? 0 : interpolate(frame, [18, 70], [240, 0], { extrapolateRight: "clamp" })}
              opacity={arrowOpacity}
            />
          );
        })}

        {config.dots?.map((dot, idx) => {
          const dOp = interpolate(frame, [10 + idx * 6, 22 + idx * 6], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
          return (
            <g key={idx} opacity={dOp}>
              <circle cx={dot.x} cy={dot.y} r="4.2" fill="#7a2012" stroke="#f5e6c8" strokeWidth="1.4" />
              {dot.label && (
                <text x={dot.x + 7} y={dot.y + 4} fontSize="10.5" fontFamily="Georgia, serif" fontWeight="700" fill="#2f1b0a">
                  {dot.label}
                </text>
              )}
            </g>
          );
        })}

        {/* Compass */}
        <g transform="translate(365, 345)" opacity={0.55}>
          <circle cx="0" cy="0" r="15" fill="none" stroke="#5c3b1a" strokeWidth="1" />
          <path d="M 0 -18 L 3 -3 L 18 0 L 3 3 L 0 18 L -3 3 L -18 0 L -3 -3 Z" fill="#5c3b1a" />
          <text x="-3.5" y="-21" fontSize="8" fontFamily="Georgia, serif" fill="#5c3b1a">N</text>
        </g>
      </svg>
    </div>
  );
};

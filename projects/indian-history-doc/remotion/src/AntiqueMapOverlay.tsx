import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

interface AntiqueMapOverlayProps {
  mapType: string;
  durationInFrames: number;
  fullScreen?: boolean;
}

const EMPIRE_CONFIG: Record<
  string,
  {
    title: string;
    subtitle: string;
    path?: string;
    color: string;
    secondaryPath?: string;
    secondaryColor?: string;
    dots?: Array<{ x: number; y: number; label?: string }>;
    arrows?: Array<{ d: string }>;
    borderLine?: string;
  }
> = {
  subcontinent: {
    title: "The Indian Subcontinent",
    subtitle: "5,000 Years of History",
    color: "rgba(212, 168, 83, 0.28)",
    path: "M 135 120 L 185 85 L 250 75 L 295 100 L 345 125 L 395 135 L 430 155 L 410 195 L 365 200 L 335 245 L 285 335 L 250 420 L 235 450 L 215 415 L 185 335 L 165 265 L 130 235 L 145 205 L 115 185 L 105 150 Z",
  },
  indus: {
    title: "Indus Valley Civilization",
    subtitle: "c. 2600 – 1900 BCE",
    color: "rgba(201, 138, 62, 0.45)",
    path: "M 118 148 L 175 112 L 215 128 L 210 185 L 175 235 L 135 242 L 108 212 Z",
    dots: [
      { x: 148, y: 198, label: "Mohenjo-daro" },
      { x: 185, y: 145, label: "Harappa" },
      { x: 158, y: 245, label: "Lothal" },
    ],
  },
  mahajanapadas: {
    title: "The Sixteen Mahajanapadas",
    subtitle: "6th – 5th Century BCE",
    color: "rgba(212, 168, 83, 0.35)",
    dots: [
      { x: 165, y: 110 },
      { x: 195, y: 125 },
      { x: 225, y: 142 },
      { x: 250, y: 148 },
      { x: 270, y: 158 },
      { x: 295, y: 162 },
      { x: 320, y: 170, label: "Magadha" },
      { x: 345, y: 178 },
      { x: 245, y: 175 },
      { x: 218, y: 182 },
      { x: 265, y: 192 },
      { x: 290, y: 188 },
      { x: 220, y: 215 },
      { x: 250, y: 228 },
      { x: 280, y: 218 },
      { x: 315, y: 195 },
    ],
  },
  maurya: {
    title: "The Maurya Empire",
    subtitle: "c. 322 – 185 BCE",
    color: "rgba(184, 92, 56, 0.44)",
    path: "M 105 135 L 185 90 L 265 95 L 350 135 L 385 168 L 350 220 L 290 310 L 255 385 L 222 385 L 185 310 L 155 235 L 115 215 Z",
    dots: [
      { x: 322, y: 172, label: "Pataliputra" },
      { x: 320, y: 248, label: "Kalinga" },
    ],
  },
  gupta: {
    title: "The Gupta Empire",
    subtitle: "4th – 6th Century CE",
    color: "rgba(218, 165, 62, 0.45)",
    path: "M 165 135 L 235 120 L 320 142 L 372 168 L 355 218 L 285 245 L 205 245 L 155 215 Z",
    dots: [
      { x: 322, y: 172, label: "Pataliputra" },
      { x: 225, y: 212, label: "Ujjain" },
    ],
  },
  chola: {
    title: "The Chola Empire",
    subtitle: "c. 1010 CE",
    color: "rgba(196, 130, 52, 0.48)",
    path: "M 225 320 L 285 285 L 330 220 L 350 245 L 270 375 L 240 435 L 218 410 Z",
    dots: [{ x: 254, y: 395, label: "Thanjavur" }],
    arrows: [
      { d: "M 262 395 Q 350 385 435 420" },
      { d: "M 265 390 Q 370 340 455 370" },
    ],
  },
  delhi_sultanate: {
    title: "Delhi Sultanate & Vijayanagara",
    subtitle: "13th – 16th Century CE",
    color: "rgba(176, 108, 60, 0.42)",
    path: "M 135 125 L 225 105 L 340 145 L 375 182 L 330 235 L 220 245 L 155 210 Z",
    secondaryPath: "M 190 315 L 275 300 L 285 375 L 245 430 L 215 395 Z",
    secondaryColor: "rgba(218, 165, 62, 0.45)",
    dots: [
      { x: 225, y: 148, label: "Delhi" },
      { x: 225, y: 342, label: "Hampi" },
    ],
  },
  mughal: {
    title: "The Mughal Empire",
    subtitle: "1526 – 1707 CE",
    color: "rgba(178, 84, 52, 0.46)",
    path: "M 115 130 L 195 92 L 285 112 L 375 155 L 385 205 L 325 275 L 265 355 L 215 350 L 175 265 L 135 215 Z",
    dots: [
      { x: 225, y: 148, label: "Delhi" },
      { x: 238, y: 162, label: "Agra" },
    ],
  },
  maratha: {
    title: "The Maratha Confederacy",
    subtitle: "18th Century CE",
    color: "rgba(214, 128, 44, 0.46)",
    path: "M 178 215 L 245 162 L 318 195 L 332 252 L 265 335 L 205 332 L 182 278 Z",
    dots: [{ x: 196, y: 292, label: "Raigad" }],
  },
  eic: {
    title: "East India Company Expansion",
    subtitle: "1757 – 1857 CE",
    color: "rgba(158, 68, 62, 0.44)",
    path: "M 135 135 L 235 112 L 365 155 L 395 202 L 335 275 L 265 385 L 235 445 L 205 385 L 165 245 Z",
    dots: [
      { x: 358, y: 192, label: "Calcutta" },
      { x: 268, y: 365, label: "Madras" },
      { x: 185, y: 282, label: "Bombay" },
    ],
  },
  partition: {
    title: "Partition of British India",
    subtitle: "15 August 1947",
    color: "rgba(212, 168, 83, 0.25)",
    path: "M 185 100 L 285 110 L 365 155 L 375 210 L 315 275 L 250 435 L 205 355 L 170 240 L 185 165 Z",
    secondaryPath: "M 115 135 L 185 105 L 195 165 L 165 225 L 120 215 Z",
    secondaryColor: "rgba(130, 165, 130, 0.40)",
    borderLine: "M 192 108 L 198 145 L 178 185 L 165 225 M 355 155 L 358 195",
    dots: [
      { x: 225, y: 148, label: "New Delhi" },
      { x: 138, y: 215, label: "Karachi" },
    ],
  },
};

export const AntiqueMapOverlay: React.FC<AntiqueMapOverlayProps> = ({
  mapType,
  durationInFrames,
  fullScreen = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const config = EMPIRE_CONFIG[mapType];
  if (!config) return null;

  // Show map for first ~9s of beat (or full beat if fullScreen)
  const displayFrames = fullScreen ? durationInFrames : Math.min(durationInFrames, Math.round(9.5 * fps));
  if (frame > displayFrames) return null;

  const fadeIn = interpolate(frame, [0, 22], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(frame, [displayFrames - 25, displayFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const opacity = Math.min(fadeIn, fadeOut);

  const reveal = spring({
    frame: Math.max(0, frame - 8),
    fps,
    config: { damping: 24, stiffness: 60 },
  });

  const containerStyle: React.CSSProperties = fullScreen
    ? {
        position: "absolute",
        inset: 0,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        opacity,
        pointerEvents: "none",
      }
    : {
        position: "absolute",
        top: 68,
        right: 68,
        width: 540,
        height: 560,
        borderRadius: 12,
        background: "radial-gradient(circle at center, rgba(242, 226, 192, 0.94), rgba(214, 186, 136, 0.92))",
        border: "2px solid rgba(120, 84, 40, 0.65)",
        boxShadow: "0 24px 60px rgba(0, 0, 0, 0.65), inset 0 0 40px rgba(102, 66, 26, 0.25)",
        padding: 20,
        opacity,
        transform: `translateY(${interpolate(reveal, [0, 1], [18, 0])}px)`,
        pointerEvents: "none",
      };

  return (
    <div style={containerStyle}>
      {!fullScreen && (
        <div style={{ textAlign: "center", marginBottom: 6 }}>
          <div
            style={{
              fontFamily: "Georgia, 'Times New Roman', serif",
              fontSize: 22,
              fontWeight: 700,
              color: "#3d2610",
              letterSpacing: 0.6,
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
      )}

      <svg
        viewBox="60 55 420 420"
        style={{
          width: "100%",
          height: fullScreen ? "82%" : "86%",
          filter: fullScreen ? "drop-shadow(0 8px 28px rgba(0,0,0,0.65))" : undefined,
        }}
      >
        {/* Subtle antique latitude/longitude grid */}
        <g stroke="rgba(110, 74, 34, 0.16)" strokeWidth="1" strokeDasharray="4 4">
          <line x1="60" y1="150" x2="480" y2="150" />
          <line x1="60" y1="250" x2="480" y2="250" />
          <line x1="60" y1="350" x2="480" y2="350" />
          <line x1="160" y1="55" x2="160" y2="475" />
          <line x1="260" y1="55" x2="260" y2="475" />
          <line x1="360" y1="55" x2="360" y2="475" />
        </g>

        {/* Subcontinent base coastline */}
        <path
          d="M 105 150 L 115 185 L 145 205 L 130 235 L 165 265 L 185 335 L 215 415 L 235 450 L 250 420 L 285 335 L 335 245 L 365 200 L 410 195 L 430 155 L 395 135 L 345 125 L 295 100 L 250 75 L 185 85 L 135 120 Z"
          fill={fullScreen ? "rgba(235, 212, 168, 0.22)" : "rgba(236, 218, 178, 0.55)"}
          stroke={fullScreen ? "rgba(240, 208, 140, 0.7)" : "#5c3b1a"}
          strokeWidth="2.2"
        />

        {/* Major rivers: Indus & Ganges */}
        <path
          d="M 210 92 Q 178 135 148 205"
          fill="none"
          stroke={fullScreen ? "rgba(180, 200, 210, 0.45)" : "rgba(68, 108, 130, 0.45)"}
          strokeWidth="1.6"
        />
        <path
          d="M 225 125 Q 285 155 362 190"
          fill="none"
          stroke={fullScreen ? "rgba(180, 200, 210, 0.45)" : "rgba(68, 108, 130, 0.45)"}
          strokeWidth="1.6"
        />

        {/* Animated Territory */}
        {config.path && (
          <path
            d={config.path}
            fill={config.color}
            stroke="#8a2e1b"
            strokeWidth="2.4"
            opacity={reveal}
            transform={`translate(245, 250) scale(${0.92 + 0.08 * reveal}) translate(-245, -250)`}
          />
        )}

        {config.secondaryPath && (
          <path
            d={config.secondaryPath}
            fill={config.secondaryColor}
            stroke="#4e4028"
            strokeWidth="2"
            opacity={reveal}
          />
        )}

        {/* Animated Partition Border Line */}
        {config.borderLine && (
          <path
            d={config.borderLine}
            fill="none"
            stroke="#a81c1c"
            strokeWidth="3.5"
            strokeDasharray="300"
            strokeDashoffset={interpolate(frame, [20, 90], [300, 0], { extrapolateRight: "clamp" })}
          />
        )}

        {/* Chola Overseas Naval Arrows */}
        {config.arrows?.map((arr, idx) => (
          <path
            key={idx}
            d={arr.d}
            fill="none"
            stroke="#8a2e1b"
            strokeWidth="2.5"
            strokeDasharray="6 4"
            opacity={interpolate(frame, [25 + idx * 12, 55 + idx * 12], [0, 0.9], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            })}
          />
        ))}

        {/* Cities / Kingdoms Dots */}
        {config.dots?.map((dot, idx) => {
          const dotOpacity = interpolate(frame, [12 + idx * 4, 24 + idx * 4], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
          return (
            <g key={idx} opacity={dotOpacity}>
              <circle cx={dot.x} cy={dot.y} r="4.5" fill="#7a2012" stroke="#f5e6c8" strokeWidth="1.4" />
              {dot.label && (
                <text
                  x={dot.x + 8}
                  y={dot.y + 4}
                  fontSize="11.5"
                  fontFamily="Georgia, serif"
                  fontWeight="700"
                  fill={fullScreen ? "#f5e6c8" : "#2f1b0a"}
                >
                  {dot.label}
                </text>
              )}
            </g>
          );
        })}

        {/* Compass Rose */}
        <g transform="translate(415, 405)" opacity={0.55}>
          <circle cx="0" cy="0" r="18" fill="none" stroke="#5c3b1a" strokeWidth="1" />
          <path d="M 0 -22 L 4 -4 L 22 0 L 4 4 L 0 22 L -4 4 L -22 0 L -4 -4 Z" fill="#5c3b1a" />
          <text x="-4" y="-25" fontSize="9" fontFamily="Georgia, serif" fill="#5c3b1a">
            N
          </text>
        </g>
      </svg>
    </div>
  );
};

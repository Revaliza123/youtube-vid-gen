import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

interface AntiqueMapOverlayProps {
  mapType: string;
  durationInFrames: number;
}

interface NodeDot {
  x: number;
  y: number;
  label: string;
  fire?: boolean;
  fadeOut?: boolean;
  question?: boolean;
}

const NODES = {
  mycenae: { x: 98, y: 148, label: "Mycenae" },
  pylos: { x: 86, y: 168, label: "Pylos" },
  hattusa: { x: 185, y: 112, label: "Hattusa" },
  cyprus: { x: 196, y: 196, label: "Cyprus" },
  ugarit: { x: 228, y: 185, label: "Ugarit" },
  emar: { x: 256, y: 178, label: "Emar" },
  carchemish: { x: 245, y: 162, label: "Carchemish" },
  mitanni: { x: 272, y: 162, label: "Mitanni" },
  assyria: { x: 325, y: 175, label: "Assyria" },
  babylon: { x: 350, y: 248, label: "Babylon" },
  egypt: { x: 185, y: 342, label: "Egypt" },
};

export const AntiqueMapOverlay: React.FC<AntiqueMapOverlayProps> = ({
  mapType,
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (!mapType) return null;

  const fadeIn = interpolate(frame, [0, 16], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(frame, [Math.max(16, durationInFrames - 18), durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const opacity = Math.min(fadeIn, fadeOut);
  const progress = frame / Math.max(durationInFrames, 1);

  const reveal = spring({
    frame: Math.max(0, frame - 4),
    fps,
    config: { damping: 24, stiffness: 65 },
  });

  let title = "Eastern Mediterranean";
  let subtitle = "c. 1200 BC";
  let zoomTransform = "";
  let dots: NodeDot[] = [];
  let lines: Array<{ x1: number; y1: number; x2: number; y2: number; color?: string; dashed?: boolean }> = [];
  let showHittitePoly = false;
  let hittiteOpacity = 0.42;
  let showMitanniLabel = false;

  switch (mapType) {
    case "ugarit_zoom":
      title = "Kingdom of Ugarit";
      subtitle = "Syrian Coast, c. 1185 BC";
      dots = [{ ...NODES.ugarit, fire: true }];
      zoomTransform = `translate(${-90 * reveal}px, ${-40 * reveal}px) scale(${1 + 0.35 * reveal})`;
      break;
    case "powers_fade":
      title = "Fall of the Great Powers";
      subtitle = "c. 1200 – 1177 BC";
      dots = [
        { ...NODES.hattusa, fadeOut: true },
        { ...NODES.mycenae, fadeOut: true },
        { ...NODES.ugarit, fadeOut: true },
        { ...NODES.egypt },
      ];
      break;
    case "club_of_kings":
      title = "The Club of Great Kings";
      subtitle = "1500 – 1200 BC";
      dots = [NODES.egypt, NODES.hattusa, NODES.babylon, NODES.assyria, NODES.mitanni, NODES.mycenae];
      showHittitePoly = true;
      break;
    case "diplomatic_web":
      title = "International System";
      subtitle = "Diplomacy & Trade";
      dots = [NODES.egypt, NODES.hattusa, NODES.babylon, NODES.mitanni, NODES.mycenae];
      lines = [
        { x1: NODES.egypt.x, y1: NODES.egypt.y, x2: NODES.hattusa.x, y2: NODES.hattusa.y },
        { x1: NODES.egypt.x, y1: NODES.egypt.y, x2: NODES.mitanni.x, y2: NODES.mitanni.y },
        { x1: NODES.egypt.x, y1: NODES.egypt.y, x2: NODES.babylon.x, y2: NODES.babylon.y },
        { x1: NODES.hattusa.x, y1: NODES.hattusa.y, x2: NODES.mycenae.x, y2: NODES.mycenae.y },
        { x1: NODES.hattusa.x, y1: NODES.hattusa.y, x2: NODES.babylon.x, y2: NODES.babylon.y },
      ];
      break;
    case "copper_tin_routes":
      title = "The Bronze Trade";
      subtitle = "Copper from Cyprus · Tin from Central Asia";
      dots = [NODES.cyprus, NODES.ugarit, { x: 400, y: 140, label: "Central Asia (Tin)" }];
      lines = [
        { x1: NODES.cyprus.x, y1: NODES.cyprus.y, x2: NODES.ugarit.x, y2: NODES.ugarit.y, color: "#b85c38" },
        { x1: 400, y1: 140, x2: NODES.ugarit.x, y2: NODES.ugarit.y, color: "#3d6b82", dashed: true },
      ];
      break;
    case "uluburun_origins":
      title = "Uluburun Cargo Origins";
      subtitle = "Three Continents on One Ship";
      dots = [
        { x: 155, y: 158, label: "Uluburun" },
        NODES.cyprus,
        NODES.egypt,
        { x: 98, y: 75, label: "Baltic Amber" },
        { x: 385, y: 165, label: "Central Asia" },
      ];
      lines = [
        { x1: NODES.cyprus.x, y1: NODES.cyprus.y, x2: 155, y2: 158 },
        { x1: NODES.egypt.x, y1: NODES.egypt.y, x2: 155, y2: 158 },
        { x1: 98, y1: 75, x2: 155, y2: 158, dashed: true },
        { x1: 385, y1: 165, x2: 155, y2: 158, dashed: true },
      ];
      break;
    case "trade_web_red":
      title = "Systemic Fragility";
      subtitle = "Connected & Vulnerable";
      dots = [NODES.egypt, NODES.hattusa, NODES.ugarit, NODES.mycenae, NODES.cyprus];
      lines = [
        { x1: NODES.egypt.x, y1: NODES.egypt.y, x2: NODES.ugarit.x, y2: NODES.ugarit.y, color: "#b82525" },
        { x1: NODES.ugarit.x, y1: NODES.ugarit.y, x2: NODES.hattusa.x, y2: NODES.hattusa.y, color: "#b82525" },
        { x1: NODES.cyprus.x, y1: NODES.cyprus.y, x2: NODES.mycenae.x, y2: NODES.mycenae.y, color: "#b82525" },
      ];
      break;
    case "destruction_fires":
      title = "The Wave of Destruction";
      subtitle = "After 1200 BC";
      dots = [
        { ...NODES.ugarit, fire: true },
        { ...NODES.emar, fire: true },
        { ...NODES.pylos, fire: true },
        { ...NODES.mycenae, fire: true },
        { ...NODES.cyprus, fire: true },
        { ...NODES.hattusa, fire: true },
      ];
      break;
    case "hittite_fade":
      title = "The Hittite Empire";
      subtitle = "Erased c. 1180 BC";
      showHittitePoly = true;
      hittiteOpacity = interpolate(progress, [0, 1], [0.55, 0.03]);
      dots = [{ ...NODES.hattusa, fadeOut: true }];
      break;
    case "sea_peoples_targets":
      title = "Medinet Habu Inscription";
      subtitle = "Lands Claimed Destroyed, c. 1177 BC";
      dots = [
        { ...NODES.hattusa, label: "Hatti", fire: true },
        { x: 198, y: 158, label: "Cilicia", fire: true },
        { ...NODES.carchemish, fire: true },
        { x: 132, y: 132, label: "Arzawa", fire: true },
        { ...NODES.cyprus, fire: true },
      ];
      break;
    case "sea_peoples_origins":
      title = "Origins of the Sea Peoples";
      subtitle = "Debated by Scholars";
      dots = [
        { x: 105, y: 145, label: "Aegean?", question: true },
        { x: 130, y: 125, label: "W. Anatolia?", question: true },
        { x: 75, y: 185, label: "Sicily / Sardinia?", question: true },
        NODES.egypt,
      ];
      lines = [
        { x1: 105, y1: 145, x2: NODES.egypt.x, y2: NODES.egypt.y, dashed: true, color: "#8a2e1b" },
        { x1: 130, y1: 125, x2: NODES.egypt.x, y2: NODES.egypt.y, dashed: true, color: "#8a2e1b" },
        { x1: 75, y1: 185, x2: NODES.egypt.x, y2: NODES.egypt.y, dashed: true, color: "#8a2e1b" },
      ];
      break;
    case "trade_web_off":
    case "trade_fade_out":
      title = "Collapse of the Network";
      subtitle = "Trade Routes Severed";
      dots = [NODES.egypt, NODES.hattusa, NODES.ugarit, NODES.mycenae];
      lines = [
        {
          x1: NODES.egypt.x,
          y1: NODES.egypt.y,
          x2: NODES.ugarit.x,
          y2: NODES.ugarit.y,
          color: `rgba(120, 40, 20, ${1 - progress})`,
          dashed: true,
        },
        {
          x1: NODES.hattusa.x,
          y1: NODES.hattusa.y,
          x2: NODES.mycenae.x,
          y2: NODES.mycenae.y,
          color: `rgba(120, 40, 20, ${1 - progress})`,
          dashed: true,
        },
      ];
      break;
    case "fragmentation_map":
      title = "Fragmentation";
      subtitle = "City-States & Egyptian Retreat";
      dots = [
        { x: 245, y: 162, label: "Neo-Hittite States" },
        { x: 228, y: 215, label: "Levant Lost" },
        NODES.egypt,
      ];
      break;
    case "iron_age_map":
      title = "The Iron Age Dawn";
      subtitle = "New Peoples Rise";
      dots = [
        { x: 220, y: 255, label: "Philistines" },
        { x: 255, y: 215, label: "Arameans" },
        { x: 235, y: 245, label: "Early Israelites" },
        NODES.assyria,
      ];
      break;
    case "mitanni_zoom":
      title = "Next Episode";
      subtitle = "Northern Syria";
      dots = [NODES.mitanni];
      showMitanniLabel = true;
      zoomTransform = `translate(${-115 * reveal}px, ${-30 * reveal}px) scale(${1 + 0.35 * reveal})`;
      break;
  }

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
        pointerEvents: "none",
      }}
    >
      <div style={{ textAlign: "center", marginBottom: 6 }}>
        <div style={{ fontFamily: "Georgia, serif", fontSize: 22, fontWeight: 700, color: "#3d2610" }}>
          {title}
        </div>
        <div style={{ fontFamily: "Georgia, serif", fontSize: 14, color: "#6b4722", fontStyle: "italic" }}>
          {subtitle}
        </div>
      </div>

      <svg viewBox="55 55 365 340" style={{ width: "100%", height: "85%", overflow: "hidden" }}>
        <g transform={zoomTransform}>
          {/* Grid */}
          <g stroke="rgba(110, 74, 34, 0.15)" strokeWidth="1" strokeDasharray="4 4">
            <line x1="55" y1="140" x2="420" y2="140" />
            <line x1="55" y1="230" x2="420" y2="230" />
            <line x1="55" y1="320" x2="420" y2="320" />
            <line x1="150" y1="55" x2="150" y2="395" />
            <line x1="250" y1="55" x2="250" y2="395" />
            <line x1="350" y1="55" x2="350" y2="395" />
          </g>

          {/* Greece, Anatolia, Levant, Egypt & Mesopotamia */}
          <path
            d="M 65 110 L 110 115 L 105 170 L 82 175 L 65 140 Z"
            fill="rgba(236, 218, 178, 0.6)"
            stroke="#5c3b1a"
            strokeWidth="1.6"
          />
          <path
            d="M 122 92 L 265 86 L 325 115 L 408 168 L 408 305 L 345 278 L 268 250 L 235 280 L 220 375 L 145 375 L 155 310 L 212 280 L 228 220 L 225 168 L 122 158 Z"
            fill="rgba(236, 218, 178, 0.6)"
            stroke="#5c3b1a"
            strokeWidth="1.8"
          />

          {/* Hittite Territory */}
          {showHittitePoly && (
            <path
              d="M 135 98 L 240 94 L 265 155 L 235 190 L 175 162 L 132 152 Z"
              fill={`rgba(184, 84, 48, ${hittiteOpacity})`}
              stroke={`rgba(138, 46, 27, ${hittiteOpacity + 0.25})`}
              strokeWidth="2"
            />
          )}

          {/* Lines */}
          {lines.map((ln, idx) => (
            <line
              key={idx}
              x1={ln.x1}
              y1={ln.y1}
              x2={ln.x2}
              y2={ln.y2}
              stroke={ln.color || "#8a2e1b"}
              strokeWidth="2.2"
              strokeDasharray={ln.dashed ? "5 4" : undefined}
              opacity={interpolate(frame, [idx * 6, idx * 6 + 18], [0, 0.9], {
                extrapolateLeft: "clamp",
                extrapolateRight: "clamp",
              })}
            />
          ))}

          {/* Dots */}
          {dots.map((dot, idx) => {
            const appear = interpolate(frame, [idx * 10, idx * 10 + 18], [0, 1], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });
            const dOp = dot.fadeOut ? appear * interpolate(progress, [0.4, 1], [1, 0.15]) : appear;
            const pulse = dot.fire ? 1 + 0.28 * Math.sin(frame * 0.25 + idx) : 1;
            return (
              <g key={idx} opacity={dOp}>
                {dot.fire && (
                  <circle cx={dot.x} cy={dot.y} r={9 * pulse} fill="rgba(210, 62, 24, 0.35)" />
                )}
                <circle
                  cx={dot.x}
                  cy={dot.y}
                  r="4.5"
                  fill={dot.fire ? "#c92a1d" : "#7a2012"}
                  stroke="#f5e6c8"
                  strokeWidth="1.4"
                />
                <text
                  x={dot.x + 8}
                  y={dot.y + 4}
                  fontSize="10.5"
                  fontFamily="Georgia, serif"
                  fontWeight="700"
                  fill="#2f1b0a"
                >
                  {dot.label}
                </text>
              </g>
            );
          })}

          {showMitanniLabel && (
            <text
              x="255"
              y="142"
              fontSize="18"
              fontFamily="Georgia, serif"
              fontWeight="700"
              fill="#8a2e1b"
              letterSpacing="2"
              opacity={reveal}
            >
              MITANNI
            </text>
          )}
        </g>
      </svg>
    </div>
  );
};

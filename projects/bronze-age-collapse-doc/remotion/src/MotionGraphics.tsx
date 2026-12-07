import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

interface MotionGraphicsProps {
  type: string;
  durationInFrames: number;
}

export const MotionGraphics: React.FC<MotionGraphicsProps> = ({ type, durationInFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (!type) return null;

  const fadeIn = interpolate(frame, [0, 15], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(frame, [Math.max(15, durationInFrames - 15), durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const opacity = Math.min(fadeIn, fadeOut);
  const progress = spring({ frame, fps, config: { damping: 22, stiffness: 65 } });

  if (type === "title_collapse") {
    return (
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity, pointerEvents: "none" }}>
        <div
          style={{
            padding: "28px 56px",
            background: "rgba(16, 10, 5, 0.78)",
            borderTop: "2px solid #d4a853",
            borderBottom: "2px solid #d4a853",
            textAlign: "center",
            transform: `scale(${0.94 + 0.06 * progress})`,
          }}
        >
          <div style={{ fontFamily: "Georgia, serif", fontSize: 56, fontWeight: 700, color: "#e6c16e", letterSpacing: 2.5 }}>
            The Late Bronze Age Collapse
          </div>
          <div style={{ marginTop: 8, fontFamily: "Georgia, serif", fontSize: 22, color: "#d8c39b", letterSpacing: 2 }}>
            c. 1200 – 1150 BC
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  if (type === "bronze_alloy") {
    const cuW = interpolate(progress, [0, 1], [0, 90]);
    const snW = interpolate(progress, [0, 1], [0, 10]);
    return (
      <div
        style={{
          position: "absolute",
          top: 72,
          right: 68,
          width: 520,
          padding: "24px 28px",
          background: "rgba(18, 12, 6, 0.88)",
          border: "1.5px solid rgba(212, 168, 83, 0.75)",
          borderRadius: 10,
          opacity,
          pointerEvents: "none",
        }}
      >
        <div style={{ fontFamily: "Georgia, serif", fontSize: 22, color: "#e6c16e", marginBottom: 14, fontWeight: 700 }}>
          The Recipe for Bronze
        </div>
        <div style={{ display: "flex", height: 34, borderRadius: 6, overflow: "hidden", border: "1px solid #5c3b1a" }}>
          <div style={{ width: `${cuW}%`, background: "#b85c38", display: "flex", alignItems: "center", justifyContent: "center", color: "#fff", fontSize: 15, fontFamily: "Georgia, serif" }}>
            90% Copper
          </div>
          <div style={{ width: `${snW}%`, background: "#98a8b5", display: "flex", alignItems: "center", justifyContent: "center", color: "#111", fontSize: 13, fontFamily: "Georgia, serif", fontWeight: 700 }}>
            10%
          </div>
        </div>
        <div style={{ marginTop: 10, fontFamily: "Georgia, serif", fontSize: 16, color: "#d8c39b" }}>
          90% Copper (Cyprus) + 10% Rare Tin (Central Asia) = Bronze
        </div>
      </div>
    );
  }

  if (type === "sea_peoples_names") {
    const names = ["Peleset", "Tjeker", "Shekelesh", "Denyen", "Weshesh"];
    return (
      <div
        style={{
          position: "absolute",
          top: 72,
          right: 68,
          width: 420,
          padding: "20px 26px",
          background: "rgba(18, 12, 6, 0.86)",
          borderLeft: "3px solid #d4a853",
          opacity,
          pointerEvents: "none",
        }}
      >
        <div style={{ fontFamily: "Georgia, serif", fontSize: 18, color: "#d4a853", marginBottom: 10, letterSpacing: 1 }}>
          MEDINET HABU INSCRIPTION
        </div>
        {names.map((name, idx) => {
          const nOp = interpolate(frame, [idx * 16, idx * 16 + 14], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
          return (
            <div key={name} style={{ fontFamily: "Georgia, serif", fontSize: 28, color: "#f5e6c8", opacity: nOp, marginBottom: 6 }}>
              • {name}
            </div>
          );
        })}
      </div>
    );
  }

  if (type === "dna_europe") {
    const rot = frame * 2.5;
    return (
      <div
        style={{
          position: "absolute",
          top: 72,
          right: 68,
          width: 460,
          padding: 22,
          background: "rgba(18, 12, 6, 0.88)",
          border: "1.5px solid rgba(212, 168, 83, 0.7)",
          borderRadius: 10,
          opacity,
          pointerEvents: "none",
        }}
      >
        <div style={{ fontFamily: "Georgia, serif", fontSize: 20, color: "#e6c16e", fontWeight: 700, marginBottom: 8 }}>
          2019 Ashkelon DNA Study
        </div>
        <svg viewBox="0 0 300 120" style={{ width: "100%", height: 110 }}>
          {Array.from({ length: 14 }).map((_, i) => {
            const x = 20 + i * 19;
            const y1 = 60 + 26 * Math.sin((rot + i * 28) * (Math.PI / 180));
            const y2 = 60 - 26 * Math.sin((rot + i * 28) * (Math.PI / 180));
            return (
              <g key={i}>
                <line x1={x} y1={y1} x2={x} y2={y2} stroke="rgba(212, 168, 83, 0.45)" strokeWidth="1.5" />
                <circle cx={x} cy={y1} r="4" fill="#e6c16e" />
                <circle cx={x} cy={y2} r="4" fill="#b85c38" />
              </g>
            );
          })}
        </svg>
        <div style={{ fontFamily: "Georgia, serif", fontSize: 15, color: "#d8c39b" }}>
          Southern European ancestry detected in early Iron Age burials
        </div>
      </div>
    );
  }

  if (type === "rainfall_graph") {
    const drawLen = interpolate(frame, [10, 90], [280, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div
        style={{
          position: "absolute",
          top: 72,
          right: 68,
          width: 500,
          padding: 22,
          background: "rgba(18, 12, 6, 0.9)",
          border: "1.5px solid rgba(212, 168, 83, 0.7)",
          borderRadius: 10,
          opacity,
          pointerEvents: "none",
        }}
      >
        <div style={{ fontFamily: "Georgia, serif", fontSize: 20, color: "#e6c16e", fontWeight: 700, marginBottom: 6 }}>
          Pollen & Rainfall Record (1250 – 1100 BC)
        </div>
        <svg viewBox="0 0 340 150" style={{ width: "100%", height: 150 }}>
          <line x1="35" y1="20" x2="35" y2="120" stroke="#7a5e3a" strokeWidth="1.5" />
          <line x1="35" y1="120" x2="320" y2="120" stroke="#7a5e3a" strokeWidth="1.5" />
          <path
            d="M 45 35 L 110 42 L 155 88 L 220 106 L 305 110"
            fill="none"
            stroke="#d45c38"
            strokeWidth="3.5"
            strokeDasharray="280"
            strokeDashoffset={drawLen}
          />
          <text x="45" y="138" fontSize="11" fill="#d8c39b" fontFamily="Georgia, serif">1250 BC</text>
          <text x="265" y="138" fontSize="11" fill="#d8c39b" fontFamily="Georgia, serif">1100 BC</text>
          <text x="155" y="75" fontSize="12" fill="#e6c16e" fontFamily="Georgia, serif">Severe Drought</text>
        </svg>
      </div>
    );
  }

  if (type === "domino_chain") {
    const steps = ["Drought", "Famine", "Migration", "War", "Trade Cut"];
    return (
      <div
        style={{
          position: "absolute",
          top: 72,
          left: 68,
          right: 68,
          display: "flex",
          justifyContent: "center",
          gap: 14,
          opacity,
          pointerEvents: "none",
        }}
      >
        {steps.map((st, idx) => {
          const sOp = interpolate(frame, [idx * 16, idx * 16 + 14], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
          return (
            <div key={st} style={{ display: "flex", alignItems: "center", gap: 14, opacity: sOp }}>
              <div
                style={{
                  padding: "12px 22px",
                  background: "rgba(18, 12, 6, 0.9)",
                  border: "1.5px solid #d4a853",
                  borderRadius: 8,
                  fontFamily: "Georgia, serif",
                  fontSize: 22,
                  color: "#e6c16e",
                  fontWeight: 700,
                }}
              >
                {st}
              </div>
              {idx < steps.length - 1 && (
                <div style={{ fontSize: 26, color: "#d45c38", fontWeight: 700 }}>→</div>
              )}
            </div>
          );
        })}
      </div>
    );
  }

  if (type === "alphabet_morph") {
    const stage = frame < 55 ? 0 : frame < 110 ? 1 : 2;
    const rows = [
      { label: "Phoenician (22 Letters)", glyphs: "𐤀  𐤁  𐤂  𐤃" },
      { label: "Greek Alphabet", glyphs: "Α  Β  Γ  Δ" },
      { label: "Latin Alphabet", glyphs: "A  B  C  D" },
    ];
    return (
      <div
        style={{
          position: "absolute",
          top: 72,
          right: 68,
          width: 480,
          padding: 24,
          background: "rgba(18, 12, 6, 0.9)",
          border: "1.5px solid rgba(212, 168, 83, 0.75)",
          borderRadius: 10,
          opacity,
          pointerEvents: "none",
        }}
      >
        <div style={{ fontFamily: "Georgia, serif", fontSize: 18, color: "#d4a853", marginBottom: 12 }}>
          Evolution of the Alphabet
        </div>
        {rows.map((r, idx) => (
          <div
            key={r.label}
            style={{
              marginBottom: 10,
              opacity: stage >= idx ? 1 : 0.25,
              transition: "opacity 0.3s",
            }}
          >
            <div style={{ fontFamily: "Georgia, serif", fontSize: 14, color: "#d8c39b" }}>{r.label}</div>
            <div style={{ fontFamily: "Georgia, serif", fontSize: 32, color: "#f5e6c8", letterSpacing: 6 }}>
              {r.glyphs}
            </div>
          </div>
        ))}
      </div>
    );
  }

  return null;
};

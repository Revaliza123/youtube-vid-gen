import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

interface ThreeDSceneProps {
  sceneType: string;
  durationInFrames: number;
}

/**
 * Full-screen 3D-projected historical animations matching the warm sepia/gold documentary aesthetic.
 */
export const ThreeDScene: React.FC<ThreeDSceneProps> = ({ sceneType, durationInFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const progress = frame / Math.max(durationInFrames, 1);

  const fadeIn = interpolate(frame, [0, 22], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(frame, [Math.max(22, durationInFrames - 22), durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const opacity = Math.min(fadeIn, fadeOut);
  const enter = spring({ frame, fps, config: { damping: 24, stiffness: 55 } });

  // 1. 3D Tilted Eastern Mediterranean Empire Map Flyover
  if (sceneType === "3d_mediterranean_map") {
    const rotX = interpolate(progress, [0, 1], [48, 36]);
    const rotZ = interpolate(progress, [0, 1], [-10, 6]);
    const scale = interpolate(progress, [0, 1], [0.95, 1.14]);
    const kingdoms = [
      { x: 210, y: 175, name: "MYCENAE", delay: 8 },
      { x: 430, y: 120, name: "HATTI", delay: 22 },
      { x: 560, y: 170, name: "MITANNI", delay: 36 },
      { x: 510, y: 215, name: "UGARIT", delay: 48 },
      { x: 685, y: 210, name: "ASSYRIA", delay: 60 },
      { x: 720, y: 295, name: "BABYLON", delay: 72 },
      { x: 425, y: 420, name: "EGYPT", delay: 84 },
    ];

    return (
      <AbsoluteFill
        style={{
          background: "radial-gradient(circle at center, #261a0e 0%, #0e0904 100%)",
          perspective: "1200px",
          justifyContent: "center",
          alignItems: "center",
          opacity,
        }}
      >
        <div
          style={{
            width: 1120,
            height: 660,
            transformStyle: "preserve-3d",
            transform: `rotateX(${rotX}deg) rotateZ(${rotZ}deg) scale(${scale})`,
            background: "radial-gradient(circle at center, #e8d4a6 0%, #c8a76e 70%, #9b7843 100%)",
            border: "4px solid #6b491f",
            borderRadius: 14,
            boxShadow: "0 45px 90px rgba(0,0,0,0.85), inset 0 0 80px rgba(80,48,14,0.35)",
            position: "relative",
          }}
        >
          <svg viewBox="0 0 900 520" style={{ width: "100%", height: "100%" }}>
            {/* Grid */}
            <g stroke="rgba(90, 58, 22, 0.16)" strokeWidth="1" strokeDasharray="5 5">
              {[130, 260, 390].map((y) => (
                <line key={y} x1="40" y1={y} x2="860" y2={y} />
              ))}
              {[180, 360, 540, 720].map((x) => (
                <line key={x} x1={x} y1="30" x2={x} y2="490" />
              ))}
            </g>

            {/* Landmasses */}
            <path
              d="M 120 120 L 235 125 L 225 220 L 175 230 L 125 170 Z"
              fill="rgba(218, 192, 138, 0.65)"
              stroke="#5c3b1a"
              strokeWidth="2"
            />
            <path
              d="M 290 85 L 610 75 L 710 120 L 840 195 L 840 385 L 715 350 L 580 305 L 520 350 L 490 485 L 345 485 L 365 385 L 475 340 L 505 260 L 500 185 L 290 175 Z"
              fill="rgba(218, 192, 138, 0.65)"
              stroke="#5c3b1a"
              strokeWidth="2.2"
            />

            {/* Connecting diplomatic golden arcs */}
            {kingdoms.slice(1).map((k, idx) => {
              const op = interpolate(frame, [k.delay, k.delay + 25], [0, 0.85], {
                extrapolateLeft: "clamp",
                extrapolateRight: "clamp",
              });
              return (
                <line
                  key={idx}
                  x1={425}
                  y1={420}
                  x2={k.x}
                  y2={k.y}
                  stroke="#9c3b1c"
                  strokeWidth="2.4"
                  strokeDasharray="6 4"
                  opacity={op}
                />
              );
            })}

            {/* 3D-elevated pins */}
            {kingdoms.map((k) => {
              const p = interpolate(frame, [k.delay, k.delay + 18], [0, 1], {
                extrapolateLeft: "clamp",
                extrapolateRight: "clamp",
              });
              return (
                <g key={k.name} opacity={p}>
                  <ellipse cx={k.x} cy={k.y + 4} rx="12" ry="5" fill="rgba(40,20,5,0.45)" />
                  <line x1={k.x} y1={k.y} x2={k.x} y2={k.y - 24 * p} stroke="#5c3b1a" strokeWidth="2.5" />
                  <circle cx={k.x} cy={k.y - 24 * p} r="7" fill="#a82c18" stroke="#f5e6c8" strokeWidth="2" />
                  <text
                    x={k.x}
                    y={k.y - 38 * p}
                    textAnchor="middle"
                    fontFamily="Georgia, serif"
                    fontSize="16"
                    fontWeight="700"
                    fill="#2b1706"
                  >
                    {k.name}
                  </text>
                </g>
              );
            })}
          </svg>
        </div>
      </AbsoluteFill>
    );
  }

  // 2. 3D Rotating Cuneiform Clay Tablet (Amarna / Ugarit Letter)
  if (sceneType === "3d_cuneiform_tablet") {
    const rotY = interpolate(progress, [0, 1], [-22, 22]);
    const rotX = interpolate(progress, [0, 1], [10, -6]);
    return (
      <AbsoluteFill
        style={{
          background: "radial-gradient(circle at center, #2a1c10 0%, #0d0804 100%)",
          perspective: "1100px",
          justifyContent: "center",
          alignItems: "center",
          opacity,
        }}
      >
        <div
          style={{
            width: 500,
            height: 620,
            transformStyle: "preserve-3d",
            transform: `rotateY(${rotY}deg) rotateX(${rotX}deg) scale(${0.92 + 0.1 * enter})`,
            background: "linear-gradient(145deg, #c69f68 0%, #9b7340 55%, #6e4e24 100%)",
            borderRadius: "36px 42px 32px 38px",
            boxShadow: "-25px 35px 70px rgba(0,0,0,0.85), inset 0 0 45px rgba(45,25,8,0.55)",
            border: "3px solid #593c18",
            padding: 46,
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
          }}
        >
          {Array.from({ length: 11 }).map((_, row) => {
            const lineOp = interpolate(frame, [row * 6, row * 6 + 18], [0.25, 0.92], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });
            return (
              <div
                key={row}
                style={{
                  height: 22,
                  opacity: lineOp,
                  display: "flex",
                  gap: 14,
                  alignItems: "center",
                }}
              >
                {Array.from({ length: 8 }).map((__, col) => (
                  <div
                    key={col}
                    style={{
                      width: (row + col) % 3 === 0 ? 34 : 22,
                      height: 6,
                      background: "#3b240c",
                      boxShadow: "0 1px 0 rgba(255,220,160,0.35)",
                      transform: `rotate(${((row * 7 + col * 11) % 30) - 15}deg)`,
                      borderRadius: 2,
                    }}
                  />
                ))}
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    );
  }

  // 3. 3D Oxhide Copper Ingot & Bronze Alloy (90% Copper + 10% Tin)
  if (sceneType === "3d_bronze_ingot") {
    const rotY = interpolate(progress, [0, 1], [-28, 28]);
    const rotX = 18;
    const cuW = interpolate(enter, [0, 1], [0, 90]);
    const snW = interpolate(enter, [0, 1], [0, 10]);

    return (
      <AbsoluteFill
        style={{
          background: "radial-gradient(circle at center, #26180d 0%, #0c0703 100%)",
          perspective: "1100px",
          justifyContent: "center",
          alignItems: "center",
          opacity,
        }}
      >
        <div
          style={{
            transformStyle: "preserve-3d",
            transform: `rotateY(${rotY}deg) rotateX(${rotX}deg)`,
            marginBottom: 80,
          }}
        >
          {/* 3D Oxhide Copper Ingot SVG */}
          <svg width="560" height="360" viewBox="0 0 560 360" style={{ filter: "drop-shadow(0 30px 45px rgba(0,0,0,0.85))" }}>
            <defs>
              <linearGradient id="copperGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor="#e28c54" />
                <stop offset="50%" stopColor="#b5592a" />
                <stop offset="100%" stopColor="#692e12" />
              </linearGradient>
            </defs>
            <path
              d="M 70 60 Q 140 95 280 95 Q 420 95 490 60 L 455 180 L 490 300 Q 420 265 280 265 Q 140 265 70 300 L 105 180 Z"
              fill="url(#copperGrad)"
              stroke="#4a1d08"
              strokeWidth="6"
            />
            <path
              d="M 105 95 Q 280 120 455 95 L 430 180 L 455 265 Q 280 240 105 265 L 130 180 Z"
              fill="none"
              stroke="rgba(255,215,175,0.35)"
              strokeWidth="3"
            />
          </svg>
        </div>

        {/* Clean Gold-Serif Bronze Ratio */}
        <div style={{ width: 620, textAlign: "center" }}>
          <div style={{ fontFamily: "Georgia, serif", fontSize: 28, color: "#e6c16e", marginBottom: 14, letterSpacing: 1.5 }}>
            BRONZE ALLOY · 90% COPPER + 10% TIN
          </div>
          <div style={{ display: "flex", height: 28, borderRadius: 6, overflow: "hidden", border: "1px solid #6b491f" }}>
            <div style={{ width: `${cuW}%`, background: "#b85c38" }} />
            <div style={{ width: `${snW}%`, background: "#a7b5c2" }} />
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  // 4. 3D Sea Peoples Fleet on Undulating Horizon
  if (sceneType === "3d_sea_fleet") {
    const ships = [0, 1, 2, 3, 4, 5, 6];
    return (
      <AbsoluteFill
        style={{
          background: "linear-gradient(180deg, #1b0e08 0%, #6e2d14 55%, #b85c28 72%, #120c08 73%, #080605 100%)",
          perspective: "900px",
          overflow: "hidden",
          opacity,
        }}
      >
        {/* Glowing dusk sun */}
        <div
          style={{
            position: "absolute",
            left: "50%",
            top: "52%",
            width: 340,
            height: 340,
            transform: "translate(-50%, -50%)",
            borderRadius: "50%",
            background: "radial-gradient(circle, rgba(255,190,95,0.65) 0%, rgba(255,120,40,0) 70%)",
          }}
        />

        {/* 3D receding ocean & approaching ships */}
        {ships.map((idx) => {
          const baseScale = 0.48 + (idx % 3) * 0.22 + progress * 0.14;
          const x = 180 + idx * 245 + Math.sin(frame * 0.03 + idx) * 8;
          const y = 690 + (idx % 2) * 35 + Math.sin(frame * 0.08 + idx * 2) * 6;
          return (
            <svg
              key={idx}
              width="240"
              height="160"
              viewBox="0 0 240 160"
              style={{
                position: "absolute",
                left: x - 120,
                top: y - 120,
                transform: `scale(${baseScale})`,
              }}
            >
              {/* Hull with bird-head prow */}
              <path
                d="M 35 120 Q 120 140 205 118 L 215 80 Q 225 70 210 68 Q 202 72 200 95 Q 120 112 45 96 L 30 78 Z"
                fill="#140c07"
              />
              {/* Mast & Sail */}
              <line x1="120" y1="112" x2="120" y2="28" stroke="#140c07" strokeWidth="5" />
              <path d="M 75 40 Q 120 55 165 40 L 158 88 Q 120 96 82 88 Z" fill="#1e120b" />
            </svg>
          );
        })}
      </AbsoluteFill>
    );
  }

  // 5. 3D Trade Network Collapse (Tilted 3D Plane with Severed Connections)
  const rotX = interpolate(progress, [0, 1], [44, 52]);
  const links = [
    { x1: 200, y1: 180, x2: 450, y2: 140 },
    { x1: 450, y1: 140, x2: 520, y2: 240 },
    { x1: 520, y1: 240, x2: 430, y2: 410 },
    { x1: 200, y1: 180, x2: 430, y2: 410 },
    { x1: 520, y1: 240, x2: 720, y2: 280 },
  ];

  return (
    <AbsoluteFill
      style={{
        background: "radial-gradient(circle at center, #24160b 0%, #0b0704 100%)",
        perspective: "1200px",
        justifyContent: "center",
        alignItems: "center",
        opacity,
      }}
    >
      <div
        style={{
          width: 1080,
          height: 620,
          transformStyle: "preserve-3d",
          transform: `rotateX(${rotX}deg) scale(${0.98 + 0.08 * progress})`,
          background: "radial-gradient(circle at center, rgba(210,180,126,0.22) 0%, rgba(30,20,10,0.9) 100%)",
          border: "2px solid rgba(212,168,83,0.45)",
          borderRadius: 14,
        }}
      >
        <svg viewBox="0 0 900 520" style={{ width: "100%", height: "100%" }}>
          {links.map((ln, idx) => {
            const cutFrame = 30 + idx * 32;
            const alive = frame < cutFrame;
            const op = alive ? 0.9 : interpolate(frame, [cutFrame, cutFrame + 20], [0.9, 0.08], { extrapolateRight: "clamp" });
            return (
              <line
                key={idx}
                x1={ln.x1}
                y1={ln.y1}
                x2={ln.x2}
                y2={ln.y2}
                stroke={alive ? "#e6c16e" : "#c93828"}
                strokeWidth="3.5"
                strokeDasharray={alive ? undefined : "8 6"}
                opacity={op}
              />
            );
          })}
          {[
            { x: 200, y: 180, l: "MYCENAE" },
            { x: 450, y: 140, l: "HATTUSA" },
            { x: 520, y: 240, l: "UGARIT" },
            { x: 720, y: 280, l: "BABYLON" },
            { x: 430, y: 410, l: "EGYPT" },
          ].map((pt, idx) => (
            <g key={idx}>
              <circle cx={pt.x} cy={pt.y} r="9" fill="#d45028" stroke="#f5e6c8" strokeWidth="2" />
              <text x={pt.x} y={pt.y - 16} textAnchor="middle" fill="#f3dfb6" fontFamily="Georgia, serif" fontSize="15" fontWeight="700">
                {pt.l}
              </text>
            </g>
          ))}
        </svg>
      </div>
    </AbsoluteFill>
  );
};

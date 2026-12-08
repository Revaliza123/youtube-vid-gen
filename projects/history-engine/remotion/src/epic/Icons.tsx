import React from "react";
import type { Icon } from "./types";
import { PALETTE } from "./util";

/** Small engraved-style map icons, drawn centred on (0,0) at a nominal size of 1 = 48px. */
export const MapIcon: React.FC<{ icon: Icon; size?: number; frame?: number; color?: string }> = ({
  icon,
  size = 48,
  frame = 0,
  color = PALETTE.ink,
}) => {
  const s = size / 48;
  const fill = "#e8d6ab";
  const sw = 2.2;
  let body: React.ReactNode = null;
  switch (icon) {
    case "tablet":
      body = (
        <g>
          <rect x={-17} y={-22} width={34} height={44} rx={5} fill="#c79a64" stroke={color} strokeWidth={sw} />
          {[-12, -4, 4, 12].map((y) => (
            <path key={y} d={`M-11 ${y} h22`} stroke={color} strokeWidth={1.4} strokeDasharray="3 2.5" />
          ))}
        </g>
      );
      break;
    case "seal":
      body = (
        <g>
          <rect x={-19} y={-19} width={38} height={38} rx={3} fill="#d9c7a0" stroke={color} strokeWidth={sw} />
          {/* stylised bull: body, horn and legs */}
          <path d="M-12 6 q4 -10 16 -8 q6 1 6 -5 M-10 6 v8 M8 4 v10 M-12 6 h20" stroke={color} strokeWidth={1.8} fill="none" />
          <path d="M-12 -12 h4 M-4 -12 v-3 M2 -12 h5 M10 -14 v4" stroke={color} strokeWidth={1.6} />
        </g>
      );
      break;
    case "envelope":
      body = (
        <g>
          <rect x={-20} y={-13} width={40} height={26} rx={2} fill={fill} stroke={color} strokeWidth={sw} />
          <path d="M-20 -13 L0 3 L20 -13" stroke={color} strokeWidth={sw} fill="none" />
          <circle cx={0} cy={3} r={4} fill={PALETTE.red} />
        </g>
      );
      break;
    case "key":
      body = (
        <g>
          <circle cx={-10} cy={0} r={9} fill="none" stroke={PALETTE.gold} strokeWidth={4} />
          <path d="M-1 0 H22 M14 0 v7 M19 0 v6" stroke={PALETTE.gold} strokeWidth={4} strokeLinecap="round" />
        </g>
      );
      break;
    case "fire": {
      const fl = 1 + 0.12 * Math.sin(frame * 0.9) + 0.06 * Math.sin(frame * 2.3);
      body = (
        <g transform={`scale(${1 / fl} ${fl})`}>
          <path d="M0 18 C-14 14 -14 -2 -4 -10 C-4 -2 0 -2 2 -6 C4 -14 0 -20 0 -22 C14 -14 16 4 6 14 C4 17 2 18 0 18Z" fill="#e2701f" stroke="#7a2a0c" strokeWidth={1.6} />
          <path d="M0 15 C-6 12 -6 4 -1 0 C0 5 3 5 4 2 C8 8 5 14 0 15Z" fill="#f7c84a" />
        </g>
      );
      break;
    }
    case "question":
      body = (
        <g>
          <circle r={18} fill={fill} stroke={color} strokeWidth={sw} />
          <text y={11} textAnchor="middle" fontFamily="'EB Garamond', serif" fontSize={32} fontWeight={600} fill={color}>
            ?
          </text>
        </g>
      );
      break;
    case "boat":
      body = (
        <g>
          <path d="M-22 4 Q0 16 22 4 L16 10 Q0 18 -16 10Z" fill="#8a5a33" stroke={color} strokeWidth={sw} />
          <path d="M0 4 V-22 M0 -20 L14 -2 H0" stroke={color} strokeWidth={sw} fill={fill} />
        </g>
      );
      break;
    case "disc": {
      const pts: string[] = [];
      for (let i = 0; i < 70; i++) {
        const a = i * 0.32;
        const r = 3 + i * 0.22;
        pts.push(`${(Math.cos(a) * r).toFixed(1)},${(Math.sin(a) * r).toFixed(1)}`);
      }
      body = (
        <g>
          <circle r={19} fill="#c99962" stroke={color} strokeWidth={sw} />
          <polyline points={pts.join(" ")} fill="none" stroke={color} strokeWidth={1.3} />
        </g>
      );
      break;
    }
  }
  return <g transform={`scale(${s})`}>{body}</g>;
};

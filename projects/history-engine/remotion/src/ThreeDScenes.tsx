import React, { useMemo } from "react";
import * as THREE from "three";
import { ThreeCanvas } from "@remotion/three";
import {
  AbsoluteFill,
  Easing,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ThreeDScenePropsData } from "./types";

interface ThreeDSceneComponentProps {
  sceneType:
    | "3d_tactical_map"
    | "3d_naval_fleet"
    | "3d_timeline_corridor"
    | "3d_document_artifact"
    | "3d_force_comparison";
  durationInFrames: number;
  data?: ThreeDScenePropsData;
}

const easeSmooth = Easing.bezier(0.25, 0.1, 0.25, 1);

/**
 * 1. Smooth 3D Tactical & Maritime Map Flyover (WebGL Three.js)
 * Works for naval routes, archipelagos, empires, battle theaters, and trade networks.
 */
const TacticalMapCanvas: React.FC<{
  frame: number;
  fps: number;
  durationInFrames: number;
  data: ThreeDScenePropsData;
}> = ({ frame, fps, durationInFrames, data }) => {
  const progress = interpolate(frame, [0, Math.max(1, durationInFrames - 1)], [0, 1], {
    easing: easeSmooth,
    extrapolateRight: "clamp",
  });

  const pins = data.pins?.length
    ? data.pins
    : [
        { name: "SURABAYA", x: 1.4, z: 1.2, highlight: true },
        { name: "JAKARTA", x: -1.6, z: 0.9 },
        { name: "MAKASSAR", x: 2.6, z: -0.4 },
        { name: "MALACCA STRAIT", x: -3.2, z: -1.6 },
      ];

  const routes = data.routes?.length
    ? data.routes
    : [
        { from: [-1.6, 0.9] as [number, number], to: [1.4, 1.2] as [number, number] },
        { from: [1.4, 1.2] as [number, number], to: [2.6, -0.4] as [number, number] },
        { from: [-3.2, -1.6] as [number, number], to: [-1.6, 0.9] as [number, number] },
      ];

  // Smooth orbital camera dolly
  const camAngle = interpolate(progress, [0, 1], [-0.42, 0.32]);
  const camRadius = interpolate(progress, [0, 1], [10.8, 8.6]);
  const camY = interpolate(progress, [0, 1], [6.4, 4.9]);
  const camX = Math.sin(camAngle) * camRadius;
  const camZ = Math.cos(camAngle) * camRadius;

  // Procedural topographic relief grid
  const terrainGeom = useMemo(() => {
    const geom = new THREE.PlaneGeometry(13, 8.5, 48, 32);
    const pos = geom.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i);
      const y = pos.getY(i);
      const ridge =
        Math.sin(x * 0.75) * Math.cos(y * 0.85) * 0.34 +
        Math.sin(x * 1.6 + y * 1.1) * 0.14;
      const elevation = Math.max(0, ridge + 0.08);
      pos.setZ(i, elevation);
    }
    geom.computeVertexNormals();
    return geom;
  }, []);

  const routeCurves = useMemo(() => {
    return routes.map((r) => {
      const start = new THREE.Vector3(r.from[0], 0.32, r.from[1]);
      const end = new THREE.Vector3(r.to[0], 0.32, r.to[1]);
      const mid = start.clone().lerp(end, 0.5);
      mid.y += 1.05;
      const curve = new THREE.QuadraticBezierCurve3(start, mid, end);
      return {
        geom: new THREE.TubeGeometry(curve, 36, 0.045, 8, false),
        color: r.color || "#d4a853",
      };
    });
  }, [routes]);

  const oceanColor = data.oceanTheme === false ? "#3a2c1c" : "#10283d";
  const landColor = data.oceanTheme === false ? "#b89660" : "#8b734b";

  return (
    <ThreeCanvas
      width={1920}
      height={1080}
      camera={{ position: [camX, camY, camZ], fov: 38, near: 0.1, far: 100 }}
      onCreated={({ camera }) => {
        camera.lookAt(0, 0.2, 0);
      }}
    >
      <color attach="background" args={["#0b1117"]} />
      <fog attach="fog" args={["#0b1117", 12, 26]} />
      <ambientLight intensity={0.65} color="#f5e6cc" />
      <directionalLight position={[6, 10, 5]} intensity={1.55} color="#ffd99a" />
      <pointLight position={[-6, 4, -4]} intensity={0.6} color="#5d8fb8" />

      {/* Ocean / Base Table */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 0]}>
        <planeGeometry args={[14, 9.2]} />
        <meshStandardMaterial color={oceanColor} roughness={0.42} metalness={0.25} />
      </mesh>

      {/* Topographic Relief Mesh */}
      <mesh geometry={terrainGeom} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.04, 0]}>
        <meshStandardMaterial color={landColor} roughness={0.78} metalness={0.08} flatShading />
      </mesh>

      {/* Subtle Coordinate Grid */}
      <gridHelper args={[13.5, 18, "#d4a853", "#2b3b49"]} position={[0, 0.05, 0]} />

      {/* Animated 3D Arcs / Maritime or Strategic Routes */}
      {routeCurves.map((rc, idx) => {
        const reveal = spring({
          frame: Math.max(0, frame - idx * 14),
          fps,
          config: { damping: 24, stiffness: 60 },
        });
        return (
          <mesh key={`route_${idx}`} geometry={rc.geom} scale={[1, reveal, 1]}>
            <meshStandardMaterial
              color={rc.color}
              emissive={rc.color}
              emissiveIntensity={0.45}
              roughness={0.3}
            />
          </mesh>
        );
      })}

      {/* 3D Location Pins */}
      {pins.map((pin, idx) => {
        const rise = spring({
          frame: Math.max(0, frame - 8 - idx * 10),
          fps,
          config: { damping: 18, stiffness: 75 },
        });
        const pinH = (pin.highlight ? 1.15 : 0.8) * rise;
        const pulse = 1 + 0.12 * Math.sin(frame * 0.12 + idx);
        return (
          <group key={`pin_${idx}`} position={[pin.x, 0.25, pin.z]}>
            <mesh position={[0, pinH / 2, 0]}>
              <cylinderGeometry args={[0.035, 0.035, Math.max(0.01, pinH), 12]} />
              <meshStandardMaterial color="#e6c16e" metalness={0.65} roughness={0.25} />
            </mesh>
            <mesh position={[0, pinH + 0.12, 0]} scale={[pulse, pulse, pulse]}>
              <sphereGeometry args={[pin.highlight ? 0.18 : 0.13, 20, 20]} />
              <meshStandardMaterial
                color={pin.highlight ? "#e05a3a" : "#e6c16e"}
                emissive={pin.highlight ? "#a82c18" : "#8c6520"}
                emissiveIntensity={0.75}
                roughness={0.25}
              />
            </mesh>
            <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 0]} scale={[pulse, pulse, 1]}>
              <ringGeometry args={[0.2, 0.28, 24]} />
              <meshBasicMaterial color="#e6c16e" transparent opacity={0.55 * rise} />
            </mesh>
          </group>
        );
      })}
    </ThreeCanvas>
  );
};

/**
 * 2. Smooth 3D Naval Fleet Diorama (WebGL Three.js)
 * Stylized 3D warships gliding across animated ocean waves with cinematic camera sweep.
 */
const NavalFleetCanvas: React.FC<{
  frame: number;
  durationInFrames: number;
  data: ThreeDScenePropsData;
}> = ({ frame, durationInFrames, data }) => {
  const progress = interpolate(frame, [0, Math.max(1, durationInFrames - 1)], [0, 1], {
    easing: easeSmooth,
    extrapolateRight: "clamp",
  });

  const shipCount = Math.min(7, Math.max(2, data.shipCount || 5));
  const waveAmp = data.seaState === "storm" ? 0.22 : data.seaState === "choppy" ? 0.12 : 0.06;

  const camX = interpolate(progress, [0, 1], [-6.8, 5.4]);
  const camY = interpolate(progress, [0, 1], [3.6, 2.5]);
  const camZ = interpolate(progress, [0, 1], [8.5, 6.2]);

  const ships = useMemo(() => {
    const arr: Array<{ x: number; z: number; scale: number; phase: number }> = [];
    for (let i = 0; i < shipCount; i++) {
      const row = Math.floor(i / 2);
      const side = i === 0 ? 0 : i % 2 === 1 ? -1 : 1;
      arr.push({
        x: side * (1.8 + row * 1.1),
        z: -row * 2.2,
        scale: i === 0 ? 1.25 : 0.92,
        phase: i * 1.1,
      });
    }
    return arr;
  }, [shipCount]);

  return (
    <ThreeCanvas
      width={1920}
      height={1080}
      camera={{ position: [camX, camY, camZ], fov: 40, near: 0.1, far: 120 }}
      onCreated={({ camera }) => {
        camera.lookAt(0, 0.6, -1.2);
      }}
    >
      <color attach="background" args={["#0b1520"]} />
      <fog attach="fog" args={["#0d1926", 10, 32]} />
      <ambientLight intensity={0.55} color="#b7cde0" />
      <directionalLight position={[-8, 9, -6]} intensity={1.9} color="#ffc982" />
      <directionalLight position={[6, 4, 8]} intensity={0.75} color="#6ca0cc" />

      {/* Ocean Surface */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]}>
        <planeGeometry args={[60, 60, 24, 24]} />
        <meshStandardMaterial color="#0e2a42" roughness={0.32} metalness={0.55} />
      </mesh>
      <gridHelper args={[50, 30, "#244d6e", "#122f47"]} position={[0, 0.02, (frame * 0.04) % 1.66]} />

      {/* Stylized 3D Naval Warships in Formation */}
      {ships.map((ship, idx) => {
        const bobY = Math.sin(frame * 0.08 + ship.phase) * waveAmp;
        const roll = Math.sin(frame * 0.06 + ship.phase) * 0.045;
        const advanceZ = ship.z + interpolate(progress, [0, 1], [-1.2, 1.4]);
        return (
          <group
            key={`ship_${idx}`}
            position={[ship.x, 0.25 + bobY, advanceZ]}
            rotation={[0, 0, roll]}
            scale={[ship.scale, ship.scale, ship.scale]}
          >
            {/* Hull */}
            <mesh position={[0, 0.12, 0]}>
              <boxGeometry args={[0.52, 0.34, 2.5]} />
              <meshStandardMaterial color="#4a5866" roughness={0.5} metalness={0.45} />
            </mesh>
            {/* Bow */}
            <mesh position={[0, 0.14, 1.55]} rotation={[Math.PI / 2, 0, 0]}>
              <coneGeometry args={[0.26, 0.72, 4]} />
              <meshStandardMaterial color="#556473" roughness={0.5} metalness={0.45} />
            </mesh>
            {/* Superstructure / Bridge */}
            <mesh position={[0, 0.52, 0.15]}>
              <boxGeometry args={[0.36, 0.48, 0.85]} />
              <meshStandardMaterial color="#677787" roughness={0.45} metalness={0.4} />
            </mesh>
            {/* Radar Mast */}
            <mesh position={[0, 0.96, 0.2]}>
              <cylinderGeometry args={[0.025, 0.045, 0.6, 8]} />
              <meshStandardMaterial color="#8d9dad" roughness={0.35} metalness={0.6} />
            </mesh>
            {/* Forward Turret */}
            <mesh position={[0, 0.36, 0.88]}>
              <boxGeometry args={[0.22, 0.16, 0.3]} />
              <meshStandardMaterial color="#3c4854" roughness={0.5} metalness={0.5} />
            </mesh>
            {/* Wake Trail */}
            <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.2, -2.4]}>
              <planeGeometry args={[0.68, 2.8]} />
              <meshBasicMaterial color="#9cd0f0" transparent opacity={0.22} />
            </mesh>
          </group>
        );
      })}
    </ThreeCanvas>
  );
};

/**
 * 3. Smooth 3D Historical Timeline Corridor (WebGL Three.js)
 * Camera glides smoothly through gold-framed floating milestone monoliths.
 */
const TimelineCorridorCanvas: React.FC<{
  frame: number;
  durationInFrames: number;
  data: ThreeDScenePropsData;
}> = ({ frame, durationInFrames, data }) => {
  const progress = interpolate(frame, [0, Math.max(1, durationInFrames - 1)], [0, 1], {
    easing: easeSmooth,
    extrapolateRight: "clamp",
  });

  const events = data.events?.length
    ? data.events
    : [
        { year: "1945", title: "BKR Laut Founded" },
        { year: "1946", title: "TRI Laut Established" },
        { year: "1959", title: "Armada Modernization" },
        { year: "1962", title: "Battle of Aru Sea" },
      ];

  const span = Math.max(1, events.length - 1) * 4.2;
  const camZ = interpolate(progress, [0, 1], [5.8, 5.8 - span * 0.82]);

  return (
    <ThreeCanvas
      width={1920}
      height={1080}
      camera={{ position: [1.6, 1.35, camZ], fov: 42, near: 0.1, far: 100 }}
      onCreated={({ camera }) => {
        camera.lookAt(0, 0.9, camZ - 6);
      }}
    >
      <color attach="background" args={["#120d08"]} />
      <fog attach="fog" args={["#120d08", 8, 28]} />
      <ambientLight intensity={0.55} color="#f5e1be" />
      <directionalLight position={[5, 8, 6]} intensity={1.5} color="#ffd99a" />

      {/* Golden Chronological Spine */}
      <mesh position={[0, 0.05, -span / 2]}>
        <boxGeometry args={[0.12, 0.05, span + 12]} />
        <meshStandardMaterial color="#d4a853" emissive="#8c6520" emissiveIntensity={0.6} />
      </mesh>

      {/* Monolith Pillars */}
      {events.map((_, idx) => {
        const z = -idx * 4.2;
        const side = idx % 2 === 0 ? -1.8 : 1.8;
        return (
          <group key={`tl_${idx}`} position={[side, 1.2, z]}>
            <mesh>
              <boxGeometry args={[2.2, 1.5, 0.12]} />
              <meshStandardMaterial color="#2a1d11" roughness={0.55} metalness={0.3} />
            </mesh>
            <mesh position={[0, 0, 0.07]}>
              <boxGeometry args={[2.26, 0.06, 0.04]} />
              <meshStandardMaterial color="#e6c16e" metalness={0.8} roughness={0.2} />
            </mesh>
          </group>
        );
      })}
    </ThreeCanvas>
  );
};

/**
 * 4. Smooth 3D Document / Artifact Pedestal (WebGL Three.js)
 */
const DocumentArtifactCanvas: React.FC<{
  frame: number;
  durationInFrames: number;
}> = ({ frame, durationInFrames }) => {
  const progress = interpolate(frame, [0, Math.max(1, durationInFrames - 1)], [0, 1], {
    easing: easeSmooth,
    extrapolateRight: "clamp",
  });
  const rotY = interpolate(progress, [0, 1], [-0.38, 0.38]);
  const floatY = Math.sin(frame * 0.05) * 0.08;

  return (
    <ThreeCanvas
      width={1920}
      height={1080}
      camera={{ position: [0, 0.7, 5.8], fov: 36 }}
      onCreated={({ camera }) => camera.lookAt(0, 0.1, 0)}
    >
      <color attach="background" args={["#120c06"]} />
      <ambientLight intensity={0.6} color="#f5dfc0" />
      <directionalLight position={[4, 6, 5]} intensity={1.7} color="#ffe0a6" />
      <pointLight position={[-4, -2, 3]} intensity={0.7} color="#c48a3b" />

      <group position={[0, floatY, 0]} rotation={[0.08, rotY, 0]}>
        {/* Parchment / Archival Tablet */}
        <mesh>
          <boxGeometry args={[2.5, 3.2, 0.16]} />
          <meshStandardMaterial color="#c8a974" roughness={0.75} metalness={0.12} />
        </mesh>
        {/* Gold Seal */}
        <mesh position={[0.72, -1.05, 0.11]} rotation={[Math.PI / 2, 0, 0]}>
          <cylinderGeometry args={[0.26, 0.26, 0.06, 24]} />
          <meshStandardMaterial color="#d4a853" metalness={0.8} roughness={0.25} />
        </mesh>
      </group>
    </ThreeCanvas>
  );
};

/**
 * 5. Smooth 3D Force / Scale Comparison Diorama (WebGL Three.js)
 */
const ForceComparisonCanvas: React.FC<{
  frame: number;
  fps: number;
  durationInFrames: number;
  data: ThreeDScenePropsData;
}> = ({ frame, fps, durationInFrames, data }) => {
  const progress = interpolate(frame, [0, Math.max(1, durationInFrames - 1)], [0, 1], {
    easing: easeSmooth,
    extrapolateRight: "clamp",
  });

  const items = data.items?.length
    ? data.items
    : [
        { label: "1945", value: 18, color: "#7a8c9e" },
        { label: "1955", value: 45, color: "#9c7c48" },
        { label: "1965", value: 112, color: "#d4a853" },
      ];
  const maxVal = Math.max(...items.map((i) => i.value), 1);
  const camX = interpolate(progress, [0, 1], [-2.2, 2.2]);

  return (
    <ThreeCanvas
      width={1920}
      height={1080}
      camera={{ position: [camX, 3.2, 7.6], fov: 38 }}
      onCreated={({ camera }) => camera.lookAt(0, 1.2, 0)}
    >
      <color attach="background" args={["#0e1318"]} />
      <ambientLight intensity={0.6} />
      <directionalLight position={[5, 9, 6]} intensity={1.6} color="#ffe0a6" />
      <gridHelper args={[12, 16, "#465666", "#1d2630"]} position={[0, 0, 0]} />

      {items.map((item, idx) => {
        const rise = spring({
          frame: Math.max(0, frame - idx * 12),
          fps,
          config: { damping: 20, stiffness: 65 },
        });
        const h = Math.max(0.1, (item.value / maxVal) * 3.4 * rise);
        const x = (idx - (items.length - 1) / 2) * 2.0;
        return (
          <mesh key={`bar_${idx}`} position={[x, h / 2, 0]}>
            <boxGeometry args={[0.95, h, 0.95]} />
            <meshStandardMaterial
              color={item.color || "#d4a853"}
              roughness={0.35}
              metalness={0.45}
            />
          </mesh>
        );
      })}
    </ThreeCanvas>
  );
};

export const ThreeDScene: React.FC<ThreeDSceneComponentProps> = ({
  sceneType,
  durationInFrames,
  data = {},
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const fadeIn = interpolate(frame, [0, 18], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(
    frame,
    [Math.max(18, durationInFrames - 18), durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const opacity = Math.min(fadeIn, fadeOut);

  return (
    <AbsoluteFill style={{ opacity, backgroundColor: "#0b1117" }}>
      {sceneType === "3d_tactical_map" && (
        <TacticalMapCanvas frame={frame} fps={fps} durationInFrames={durationInFrames} data={data} />
      )}
      {sceneType === "3d_naval_fleet" && (
        <NavalFleetCanvas frame={frame} durationInFrames={durationInFrames} data={data} />
      )}
      {sceneType === "3d_timeline_corridor" && (
        <TimelineCorridorCanvas frame={frame} durationInFrames={durationInFrames} data={data} />
      )}
      {sceneType === "3d_document_artifact" && (
        <DocumentArtifactCanvas frame={frame} durationInFrames={durationInFrames} />
      )}
      {sceneType === "3d_force_comparison" && (
        <ForceComparisonCanvas frame={frame} fps={fps} durationInFrames={durationInFrames} data={data} />
      )}

      {/* Crisp Typography HUD Overlay matching History Unfolded style */}
      {(data.title || data.subtitle || data.documentQuote) && (
        <div
          style={{
            position: "absolute",
            right: 72,
            top: 64,
            maxWidth: 560,
            padding: "20px 26px",
            background: "rgba(12, 10, 8, 0.80)",
            borderRight: "3px solid #d4a853",
            textAlign: "right",
            pointerEvents: "none",
          }}
        >
          {data.eraLabel && (
            <div
              style={{
                fontFamily: "Georgia, 'Times New Roman', serif",
                fontSize: 16,
                letterSpacing: 2.2,
                color: "#d4a853",
                textTransform: "uppercase",
                marginBottom: 6,
              }}
            >
              {data.eraLabel}
            </div>
          )}
          {data.title && (
            <div
              style={{
                fontFamily: "Georgia, 'Times New Roman', serif",
                fontSize: 32,
                fontWeight: 700,
                color: "#f5ebd6",
                lineHeight: 1.2,
              }}
            >
              {data.title}
            </div>
          )}
          {data.subtitle && (
            <div
              style={{
                marginTop: 8,
                fontFamily: "Georgia, 'Times New Roman', serif",
                fontSize: 19,
                color: "#d4c3a3",
                lineHeight: 1.4,
              }}
            >
              {data.subtitle}
            </div>
          )}
          {data.documentQuote && (
            <div
              style={{
                marginTop: 12,
                fontFamily: "Georgia, 'Times New Roman', serif",
                fontStyle: "italic",
                fontSize: 21,
                color: "#f0d69c",
                lineHeight: 1.45,
              }}
            >
              &ldquo;{data.documentQuote}&rdquo;
            </div>
          )}
        </div>
      )}

      {/* Data labels for Timeline or Force Comparison */}
      {sceneType === "3d_timeline_corridor" && data.events && data.events.length > 0 && (
        <div
          style={{
            position: "absolute",
            left: 72,
            bottom: 165,
            display: "flex",
            gap: 18,
            pointerEvents: "none",
          }}
        >
          {data.events.slice(0, 5).map((ev, idx) => (
            <div
              key={`ev_badge_${idx}`}
              style={{
                padding: "10px 16px",
                background: "rgba(18, 12, 6, 0.84)",
                borderTop: "2px solid #d4a853",
                minWidth: 160,
              }}
            >
              <div style={{ fontFamily: "Georgia, serif", fontSize: 22, fontWeight: 700, color: "#e6c16e" }}>
                {ev.year}
              </div>
              <div style={{ fontFamily: "Georgia, serif", fontSize: 15, color: "#e8dcc4", marginTop: 4 }}>
                {ev.title}
              </div>
            </div>
          ))}
        </div>
      )}

      {sceneType === "3d_force_comparison" && data.items && data.items.length > 0 && (
        <div
          style={{
            position: "absolute",
            left: 72,
            bottom: 165,
            display: "flex",
            gap: 20,
            pointerEvents: "none",
          }}
        >
          {data.items.slice(0, 5).map((it, idx) => (
            <div
              key={`cmp_badge_${idx}`}
              style={{
                padding: "10px 18px",
                background: "rgba(14, 18, 24, 0.86)",
                borderLeft: `3px solid ${it.color || "#d4a853"}`,
              }}
            >
              <div style={{ fontFamily: "Georgia, serif", fontSize: 24, fontWeight: 700, color: "#f5ebd6" }}>
                {it.value}
                {it.unit ? ` ${it.unit}` : ""}
              </div>
              <div style={{ fontFamily: "Georgia, serif", fontSize: 15, color: "#cbbba0", marginTop: 2 }}>
                {it.label}
              </div>
            </div>
          ))}
        </div>
      )}
    </AbsoluteFill>
  );
};

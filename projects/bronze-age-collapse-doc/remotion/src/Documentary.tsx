import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { AntiqueMapOverlay } from "./AntiqueMapOverlay";
import { ThreeDScene } from "./ThreeDScenes";

export interface Beat {
  id: string;
  section: string;
  caption: string;
  outro?: boolean;
  startTime: number;
  endTime: number;
  duration: number;
}

export interface Shot {
  start: number;
  end: number;
  file: string;
  beatId: string;
  key: string;
  threeDScene?: string;
  mapOverlay?: string;
}

export interface SubtitleCue {
  start: number;
  end: number;
  text: string;
}

export interface TimelineData {
  title: string;
  channel: string;
  totalDuration: number;
  beats: Beat[];
  subtitles: SubtitleCue[];
}

export interface DocumentaryProps {
  timeline: TimelineData;
  shots: Shot[];
}

const KenBurnsShot: React.FC<{
  src: string;
  shotIndex: number;
  durationInFrames: number;
}> = ({ src, shotIndex, durationInFrames }) => {
  const frame = useCurrentFrame();
  const progress = frame / Math.max(durationInFrames, 1);

  const mode = shotIndex % 4;
  let scale = 1.05;
  let tx = 0;
  let ty = 0;

  if (mode === 0) {
    scale = interpolate(progress, [0, 1], [1.02, 1.1]);
    tx = interpolate(progress, [0, 1], [0, -12]);
  } else if (mode === 1) {
    scale = interpolate(progress, [0, 1], [1.1, 1.03]);
    tx = interpolate(progress, [0, 1], [-10, 10]);
  } else if (mode === 2) {
    scale = interpolate(progress, [0, 1], [1.03, 1.1]);
    ty = interpolate(progress, [0, 1], [8, -8]);
  } else {
    scale = interpolate(progress, [0, 1], [1.08, 1.02]);
    tx = interpolate(progress, [0, 1], [10, -8]);
  }

  const fadeIn = shotIndex === 0 ? 1 : interpolate(frame, [0, 24], [0, 1], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: fadeIn }}>
      <Img
        src={staticFile(src)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale}) translate(${tx}px, ${ty}px)`,
          filter: "sepia(0.26) contrast(1.07) saturate(0.88) brightness(0.92)",
        }}
      />
    </AbsoluteFill>
  );
};

export const Documentary: React.FC<DocumentaryProps> = ({ timeline, shots }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const currentSec = frame / fps;

  const activeSubtitle = timeline.subtitles.find(
    (sub) => currentSec >= sub.start && currentSec <= sub.end
  );

  // Last 20 seconds calm outro: logo on left, empty center & right for YouTube end-screen elements
  const outroFrames = Math.round(20 * fps);
  const outroStartFrame = Math.max(0, durationInFrames - outroFrames);
  const inOutro = frame >= outroStartFrame;
  const outroOpacity = inOutro
    ? interpolate(frame, [outroStartFrame, outroStartFrame + 35], [0, 1], { extrapolateRight: "clamp" })
    : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: "#120c06" }}>
      <Audio src={staticFile("assets/audio/final_mix.mp3")} />

      {/* Calm 8-10s Cinematic Shots + Full-Screen 3D Historical Animations */}
      {shots.map((shot, idx) => {
        const fromF = Math.round(shot.start * fps);
        const endF = idx === shots.length - 1 ? durationInFrames : Math.round(shot.end * fps) + 24;
        const durF = Math.max(1, endF - fromF);
        return (
          <Sequence key={`shot_${idx}`} from={fromF} durationInFrames={durF}>
            {shot.threeDScene ? (
              <ThreeDScene sceneType={shot.threeDScene} durationInFrames={durF} />
            ) : (
              <KenBurnsShot src={shot.file} shotIndex={idx} durationInFrames={durF} />
            )}
            {shot.mapOverlay && (
              <AntiqueMapOverlay mapType={shot.mapOverlay} durationInFrames={durF} />
            )}
          </Sequence>
        );
      })}

      {/* Warm golden-hour vignette */}
      <AbsoluteFill
        style={{
          background: "radial-gradient(ellipse at center, rgba(255,195,110,0.04) 45%, rgba(16,10,5,0.62) 100%)",
          pointerEvents: "none",
        }}
      />

      {/* Top-Left Antique Gold Serif Date Captions */}
      {timeline.beats.map((beat) => {
        if (!beat.caption) return null;
        const fromF = Math.round(beat.startTime * fps);
        const durF = Math.max(1, Math.round(beat.duration * fps));
        const localFrame = frame - fromF;
        const capDur = Math.min(durF, Math.round(6 * fps));
        if (localFrame < 0 || localFrame >= capDur) return null;

        const capOpacity = Math.min(
          interpolate(localFrame, [6, 22], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
          interpolate(localFrame, [capDur - 22, capDur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
        );

        return (
          <div
            key={`cap_${beat.id}`}
            style={{
              position: "absolute",
              top: 60,
              left: 68,
              opacity: capOpacity,
              padding: "8px 18px",
              background: "linear-gradient(90deg, rgba(18, 12, 6, 0.78), rgba(18, 12, 6, 0.12))",
              borderLeft: "3px solid #d4a853",
            }}
          >
            <div
              style={{
                fontFamily: "Georgia, 'Times New Roman', serif",
                fontSize: 28,
                letterSpacing: 1.2,
                color: "#e6c16e",
                textShadow: "0 2px 10px rgba(0,0,0,0.9)",
              }}
            >
              {beat.caption}
            </div>
          </div>
        );
      })}

      {/* 20-second Outro */}
      {inOutro && (
        <AbsoluteFill
          style={{
            background: `linear-gradient(90deg, rgba(14, 9, 4, ${0.78 * outroOpacity}) 0%, rgba(14, 9, 4, ${0.32 * outroOpacity}) 55%, rgba(14, 9, 4, ${0.22 * outroOpacity}) 100%)`,
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              position: "absolute",
              left: 88,
              top: 120,
              opacity: outroOpacity,
              borderLeft: "3px solid #d4a853",
              paddingLeft: 24,
            }}
          >
            <div
              style={{
                fontFamily: "Georgia, 'Times New Roman', serif",
                fontSize: 48,
                fontWeight: 700,
                color: "#e6c16e",
                letterSpacing: 3,
                textShadow: "0 4px 20px rgba(0,0,0,0.9)",
              }}
            >
              History Unfolded
            </div>
            <div
              style={{
                marginTop: 8,
                fontFamily: "Georgia, 'Times New Roman', serif",
                fontSize: 18,
                letterSpacing: 2,
                color: "#d4c098",
                textTransform: "uppercase",
              }}
            >
              Forgotten Empires · Next: Mitanni
            </div>
          </div>
        </AbsoluteFill>
      )}

      {/* Burned-in English Subtitles */}
      {activeSubtitle && (
        <div
          style={{
            position: "absolute",
            bottom: 50,
            left: 140,
            right: 140,
            display: "flex",
            justifyContent: "center",
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              fontFamily: "Georgia, 'Times New Roman', serif",
              fontSize: 36,
              lineHeight: 1.35,
              color: "#ffffff",
              textAlign: "center",
              whiteSpace: "pre-line",
              textShadow: "0 2px 6px rgba(0,0,0,0.95), 0 0 18px rgba(0,0,0,0.85)",
              padding: "6px 18px",
              borderRadius: 6,
              background: "rgba(10, 7, 3, 0.42)",
            }}
          >
            {activeSubtitle.text}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

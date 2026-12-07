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

export interface Beat {
  id: string;
  section: string;
  caption: string;
  titleCard?: string;
  mapOverlay?: string;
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

  // First frame at 0.0s must NOT be faded/black
  const fadeIn = shotIndex === 0 ? 1 : interpolate(frame, [0, 16], [0, 1], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: fadeIn }}>
      <Img
        src={staticFile(src)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale}) translate(${tx}px, ${ty}px)`,
          filter: "sepia(0.24) contrast(1.06) saturate(0.88) brightness(0.92)",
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

  // Last 20 seconds calm outro (no black frames, logo on left, empty center/right for end-screen)
  const outroFrames = Math.round(20 * fps);
  const outroStartFrame = Math.max(0, durationInFrames - outroFrames);
  const inOutro = frame >= outroStartFrame;
  const outroOpacity = inOutro
    ? interpolate(frame, [outroStartFrame, outroStartFrame + 35], [0, 1], { extrapolateRight: "clamp" })
    : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: "#140d06" }}>
      <Audio src={staticFile("assets/audio/final_mix.mp3")} />

      {/* Sentence-matched shots (<= 7.5s each except outro) */}
      {shots.map((shot, idx) => {
        const fromF = Math.round(shot.start * fps);
        const endF = idx === shots.length - 1 ? durationInFrames : Math.round(shot.end * fps) + 16;
        const durF = Math.max(1, endF - fromF);
        return (
          <Sequence key={`shot_${idx}`} from={fromF} durationInFrames={durF}>
            <KenBurnsShot src={shot.file} shotIndex={idx} durationInFrames={durF} />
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

      {/* Beat overlays: Maps, Top-Left Date Captions, Title Card */}
      {timeline.beats.map((beat) => {
        const fromF = Math.round(beat.startTime * fps);
        const durF = Math.max(1, Math.round(beat.duration * fps));
        const localFrame = frame - fromF;
        if (localFrame < 0 || localFrame >= durF) return null;

        const capDur = Math.min(durF, Math.round(6 * fps));
        const capOpacity =
          beat.caption && localFrame < capDur
            ? Math.min(
                interpolate(localFrame, [8, 26], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
                interpolate(localFrame, [capDur - 24, capDur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
              )
            : 0;

        return (
          <Sequence key={`overlay_${beat.id}`} from={fromF} durationInFrames={durF}>
            {beat.mapOverlay && (
              <AntiqueMapOverlay mapType={beat.mapOverlay} durationInFrames={durF} />
            )}

            {beat.caption && capOpacity > 0 && (
              <div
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
            )}

            {beat.titleCard && (
              <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", background: "rgba(14, 9, 4, 0.32)" }}>
                <div
                  style={{
                    textAlign: "center",
                    padding: "26px 52px",
                    borderTop: "2px solid rgba(212, 168, 83, 0.85)",
                    borderBottom: "2px solid rgba(212, 168, 83, 0.85)",
                    background: "rgba(16, 10, 5, 0.68)",
                    opacity: interpolate(localFrame, [12, 38], [0, 1], { extrapolateRight: "clamp" }),
                  }}
                >
                  <div
                    style={{
                      fontFamily: "Georgia, 'Times New Roman', serif",
                      fontSize: 58,
                      fontWeight: 700,
                      color: "#e6c16e",
                      letterSpacing: 2.5,
                      textShadow: "0 4px 20px rgba(0,0,0,0.92)",
                    }}
                  >
                    {beat.titleCard}
                  </div>
                </div>
              </AbsoluteFill>
            )}
          </Sequence>
        );
      })}

      {/* 20-second Outro: History Unfolded logo on left, empty center/right for YouTube end-screen elements */}
      {inOutro && (
        <AbsoluteFill
          style={{
            background: `linear-gradient(90deg, rgba(14, 9, 4, ${0.78 * outroOpacity}) 0%, rgba(14, 9, 4, ${0.35 * outroOpacity}) 55%, rgba(14, 9, 4, ${0.25 * outroOpacity}) 100%)`,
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
              The Hittites · Hatti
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

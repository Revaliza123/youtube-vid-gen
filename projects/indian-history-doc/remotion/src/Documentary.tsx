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
  endCard?: string;
  mapOverlay?: string;
  startTime: number;
  endTime: number;
  duration: number;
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
  mediaManifest: Record<string, string[]>;
}

const KenBurnsShot: React.FC<{
  src: string;
  shotIndex: number;
  durationInFrames: number;
}> = ({ src, shotIndex, durationInFrames }) => {
  const frame = useCurrentFrame();
  const progress = frame / Math.max(durationInFrames, 1);

  // Alternate gentle Ken Burns motions across shots
  const mode = shotIndex % 4;
  let scale = 1.06;
  let tx = 0;
  let ty = 0;

  if (mode === 0) {
    scale = interpolate(progress, [0, 1], [1.02, 1.11]);
    tx = interpolate(progress, [0, 1], [0, -14]);
  } else if (mode === 1) {
    scale = interpolate(progress, [0, 1], [1.11, 1.03]);
    tx = interpolate(progress, [0, 1], [-12, 12]);
  } else if (mode === 2) {
    scale = interpolate(progress, [0, 1], [1.04, 1.12]);
    ty = interpolate(progress, [0, 1], [10, -10]);
  } else {
    scale = interpolate(progress, [0, 1], [1.08, 1.02]);
    tx = interpolate(progress, [0, 1], [12, -10]);
  }

  // Smooth fade in & out for crossfades
  const fadeIn = shotIndex === 0 ? 1 : interpolate(frame, [0, 24], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(frame, [durationInFrames - 24, durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ opacity: Math.min(fadeIn, fadeOut) }}>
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

const BeatScene: React.FC<{
  beat: Beat;
  images: string[];
  durationInFrames: number;
}> = ({ beat, images, durationInFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const shotList = images.length > 0 ? images : ["assets/images/hook_01_2.jpg"];
  const shotCount = shotList.length;
  const overlap = 24;
  const baseShotFrames = Math.ceil(durationInFrames / shotCount);

  // Caption animation
  const captionOpacity =
    beat.caption && frame < Math.min(durationInFrames, 6 * fps)
      ? Math.min(
          interpolate(frame, [10, 32], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
          interpolate(frame, [Math.min(durationInFrames, 6 * fps) - 30, Math.min(durationInFrames, 6 * fps)], [1, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          })
        )
      : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: "#120c06" }}>
      {shotList.map((imgPath, idx) => {
        const start = Math.max(0, idx * baseShotFrames - (idx > 0 ? overlap : 0));
        const dur =
          idx === shotCount - 1
            ? durationInFrames - start
            : baseShotFrames + (idx > 0 ? overlap : 0) + overlap;
        return (
          <Sequence key={`${beat.id}_shot_${idx}`} from={start} durationInFrames={Math.max(1, dur)}>
            <KenBurnsShot src={imgPath} shotIndex={idx} durationInFrames={Math.max(1, dur)} />
          </Sequence>
        );
      })}

      {/* Warm golden-hour vignette */}
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse at center, rgba(255,195,110,0.04) 45%, rgba(16,10,5,0.62) 100%)",
          pointerEvents: "none",
        }}
      />

      {/* Animated Antique Map Overlay */}
      {beat.mapOverlay && (
        <AntiqueMapOverlay
          mapType={beat.mapOverlay}
          durationInFrames={durationInFrames}
          fullScreen={Boolean(beat.titleCard)}
        />
      )}

      {/* Elegant Serif Year/Location Caption */}
      {beat.caption && captionOpacity > 0 && (
        <div
          style={{
            position: "absolute",
            top: 64,
            left: 72,
            opacity: captionOpacity,
            padding: "10px 20px",
            background: "linear-gradient(90deg, rgba(18, 12, 6, 0.78), rgba(18, 12, 6, 0.15))",
            borderLeft: "3px solid #d4a853",
          }}
        >
          <div
            style={{
              fontFamily: "Georgia, 'Times New Roman', serif",
              fontSize: 30,
              letterSpacing: 1.4,
              color: "#f3dfb6",
              textShadow: "0 2px 10px rgba(0,0,0,0.85)",
            }}
          >
            {beat.caption}
          </div>
        </div>
      )}

      {/* Title Card (Hook) */}
      {beat.titleCard && (
        <AbsoluteFill
          style={{
            justifyContent: "center",
            alignItems: "center",
            background: "rgba(14, 9, 4, 0.35)",
          }}
        >
          <div
            style={{
              textAlign: "center",
              padding: "28px 56px",
              borderTop: "2px solid rgba(212, 168, 83, 0.8)",
              borderBottom: "2px solid rgba(212, 168, 83, 0.8)",
              background: "rgba(16, 10, 5, 0.65)",
              opacity: interpolate(frame, [15, 45], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            <div
              style={{
                fontFamily: "Georgia, 'Times New Roman', serif",
                fontSize: 64,
                fontWeight: 700,
                color: "#e6c16e",
                letterSpacing: 3,
                textShadow: "0 4px 20px rgba(0,0,0,0.9)",
              }}
            >
              {beat.titleCard}
            </div>
          </div>
        </AbsoluteFill>
      )}

      {/* End Card */}
      {beat.endCard && frame > durationInFrames - Math.round(4.5 * fps) && (
        <AbsoluteFill
          style={{
            justifyContent: "center",
            alignItems: "center",
            background: `rgba(12, 8, 4, ${interpolate(
              frame,
              [durationInFrames - Math.round(4.5 * fps), durationInFrames - Math.round(2.5 * fps)],
              [0, 0.82],
              { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
            )})`,
          }}
        >
          <div
            style={{
              textAlign: "center",
              opacity: interpolate(
                frame,
                [durationInFrames - Math.round(3.8 * fps), durationInFrames - Math.round(2.0 * fps)],
                [0, 1],
                { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
              ),
            }}
          >
            <div
              style={{
                fontFamily: "Georgia, 'Times New Roman', serif",
                fontSize: 68,
                fontWeight: 700,
                color: "#e6c16e",
                letterSpacing: 4,
                textShadow: "0 4px 24px rgba(0,0,0,0.95)",
              }}
            >
              {beat.endCard}
            </div>
            <div
              style={{
                marginTop: 14,
                fontFamily: "Georgia, 'Times New Roman', serif",
                fontSize: 22,
                letterSpacing: 3,
                color: "#d4c098",
                textTransform: "uppercase",
              }}
            >
              5000 Years of Indian History
            </div>
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

export const Documentary: React.FC<DocumentaryProps> = ({ timeline, mediaManifest }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentSec = frame / fps;

  const activeSubtitle = timeline.subtitles.find(
    (sub) => currentSec >= sub.start && currentSec <= sub.end
  );

  return (
    <AbsoluteFill style={{ backgroundColor: "#0e0904" }}>
      <Audio src={staticFile("assets/audio/final_mix.mp3")} />

      {timeline.beats.map((beat) => {
        const fromFrame = Math.round(beat.startTime * fps);
        const durFrames = Math.max(1, Math.round(beat.duration * fps));
        const images = mediaManifest[beat.id] || [];
        return (
          <Sequence key={beat.id} from={fromFrame} durationInFrames={durFrames}>
            <BeatScene beat={beat} images={images} durationInFrames={durFrames} />
          </Sequence>
        );
      })}

      {/* Burned-in English Subtitles: clean white serif font with soft shadow, bottom center */}
      {activeSubtitle && (
        <div
          style={{
            position: "absolute",
            bottom: 52,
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
              fontSize: 38,
              lineHeight: 1.35,
              color: "#ffffff",
              textAlign: "center",
              whiteSpace: "pre-line",
              textShadow: "0 2px 6px rgba(0,0,0,0.95), 0 0 18px rgba(0,0,0,0.85)",
              padding: "6px 18px",
              borderRadius: 6,
              background: "rgba(10, 7, 3, 0.38)",
            }}
          >
            {activeSubtitle.text}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ThreeDScene } from "./ThreeDScenes";
import { ColorGradePreset, DocumentaryProps, Shot } from "./types";

const GRADE_FILTERS: Record<ColorGradePreset, string> = {
  archival_warm: "sepia(0.14) contrast(1.06) saturate(0.92) brightness(0.95)",
  naval_steel: "contrast(1.08) saturate(0.86) brightness(0.94) hue-rotate(-4deg)",
  sepia_classic: "sepia(0.26) contrast(1.07) saturate(0.88) brightness(0.92)",
  neutral_cinematic: "contrast(1.05) saturate(0.96) brightness(0.96)",
};

const VideoShot: React.FC<{
  shot: Shot;
  shotIndex: number;
  durationInFrames: number;
  defaultGrade: ColorGradePreset;
}> = ({ shot, shotIndex, durationInFrames, defaultGrade }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const progress = frame / Math.max(durationInFrames, 1);

  const fadeIn =
    shotIndex === 0
      ? 1
      : interpolate(frame, [0, 16], [0, 1], { extrapolateRight: "clamp" });

  // Subtle slow documentary push-in on video footage so cuts feel cohesive
  const subtleScale = interpolate(progress, [0, 1], [1.0, 1.035]);
  const filter = GRADE_FILTERS[shot.grade || defaultGrade];
  const startFrom = Math.max(0, Math.round((shot.videoStartSec || 0) * fps));

  return (
    <AbsoluteFill style={{ opacity: fadeIn, backgroundColor: "#0e0a06" }}>
      <OffthreadVideo
        src={staticFile(shot.file || "")}
        muted
        startFrom={startFrom}
        playbackRate={shot.playbackRate || 1}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${subtleScale})`,
          filter,
        }}
      />
    </AbsoluteFill>
  );
};

const KenBurnsShot: React.FC<{
  shot: Shot;
  shotIndex: number;
  durationInFrames: number;
  defaultGrade: ColorGradePreset;
}> = ({ shot, shotIndex, durationInFrames, defaultGrade }) => {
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

  const fadeIn =
    shotIndex === 0
      ? 1
      : interpolate(frame, [0, 18], [0, 1], { extrapolateRight: "clamp" });
  const filter = GRADE_FILTERS[shot.grade || defaultGrade];

  return (
    <AbsoluteFill style={{ opacity: fadeIn }}>
      <Img
        src={staticFile(shot.file || "")}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale}) translate(${tx}px, ${ty}px)`,
          filter,
        }}
      />
    </AbsoluteFill>
  );
};

export const Documentary: React.FC<DocumentaryProps> = ({ timeline, shots }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const currentSec = frame / fps;
  const defaultGrade: ColorGradePreset = timeline.grade || "archival_warm";

  const activeSubtitle = timeline.subtitles.find(
    (sub) => currentSec >= sub.start && currentSec <= sub.end
  );

  // Last 20 seconds calm outro: logo on left, empty center & right for YouTube end-screen elements
  const outroFrames = Math.min(Math.round(20 * fps), Math.round(durationInFrames * 0.25));
  const outroStartFrame = Math.max(0, durationInFrames - outroFrames);
  const inOutro = durationInFrames >= 30 * fps && frame >= outroStartFrame;
  const outroOpacity = inOutro
    ? interpolate(frame, [outroStartFrame, outroStartFrame + 35], [0, 1], {
        extrapolateRight: "clamp",
      })
    : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: "#100b06" }}>
      <Audio src={staticFile("assets/audio/final_mix.mp3")} />

      {/* Video-Dominated Timeline: Documentary Video Clips + Smooth 3D Animations + Minority Still Images */}
      {shots.map((shot, idx) => {
        const fromF = Math.round(shot.start * fps);
        const crossfadeFrames = 16;
        const endF =
          idx === shots.length - 1
            ? durationInFrames
            : Math.min(durationInFrames, Math.round(shot.end * fps) + crossfadeFrames);
        const durF = Math.max(1, endF - fromF);

        return (
          <Sequence key={`shot_${idx}`} from={fromF} durationInFrames={durF}>
            {shot.mediaType === "video" && shot.file ? (
              <VideoShot
                shot={shot}
                shotIndex={idx}
                durationInFrames={durF}
                defaultGrade={defaultGrade}
              />
            ) : shot.mediaType === "3d" && shot.threeDScene ? (
              <ThreeDScene
                sceneType={shot.threeDScene}
                durationInFrames={durF}
                data={shot.threeDProps}
              />
            ) : (
              <KenBurnsShot
                shot={shot}
                shotIndex={idx}
                durationInFrames={durF}
                defaultGrade={defaultGrade}
              />
            )}

            {/* Optional Subject / Portrait / Archival Source Tag */}
            {shot.subjectCaption && (
              <div
                style={{
                  position: "absolute",
                  bottom: 150,
                  left: 68,
                  padding: "6px 14px",
                  background: "rgba(14, 10, 6, 0.72)",
                  borderLeft: "2px solid #d4a853",
                  fontFamily: "Georgia, 'Times New Roman', serif",
                  fontSize: 19,
                  color: "#e6d4b2",
                  pointerEvents: "none",
                }}
              >
                {shot.subjectCaption}
              </div>
            )}
          </Sequence>
        );
      })}

      {/* Subtle Documentary Vignette */}
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse at center, rgba(255,210,140,0.03) 48%, rgba(12,8,4,0.58) 100%)",
          pointerEvents: "none",
        }}
      />

      {/* Top-Left Antique Gold Serif Date / Location Captions */}
      {timeline.beats.map((beat) => {
        if (!beat.caption) return null;
        const fromF = Math.round(beat.startTime * fps);
        const durF = Math.max(1, Math.round(beat.duration * fps));
        const localFrame = frame - fromF;
        const capDur = Math.min(durF, Math.round(6 * fps));
        if (localFrame < 0 || localFrame >= capDur) return null;

        const capOpacity = Math.min(
          interpolate(localFrame, [6, 22], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          }),
          interpolate(localFrame, [capDur - 22, capDur], [1, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          })
        );

        return (
          <div
            key={`cap_${beat.id}`}
            style={{
              position: "absolute",
              top: 56,
              left: 68,
              opacity: capOpacity,
              padding: "8px 18px",
              background:
                "linear-gradient(90deg, rgba(16, 11, 6, 0.80), rgba(16, 11, 6, 0.14))",
              borderLeft: "3px solid #d4a853",
              pointerEvents: "none",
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

      {/* 20-second History Unfolded Outro (YouTube End-Screen Safe Center & Right) */}
      {inOutro && (
        <AbsoluteFill
          style={{
            background: `linear-gradient(90deg, rgba(12, 8, 4, ${0.82 * outroOpacity}) 0%, rgba(12, 8, 4, ${0.35 * outroOpacity}) 52%, rgba(12, 8, 4, ${0.22 * outroOpacity}) 100%)`,
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              position: "absolute",
              left: 88,
              top: "50%",
              transform: "translateY(-50%)",
              opacity: outroOpacity,
              maxWidth: 520,
            }}
          >
            <div
              style={{
                fontFamily: "Georgia, 'Times New Roman', serif",
                fontSize: 52,
                fontWeight: 700,
                color: "#e6c16e",
                letterSpacing: 2,
                textShadow: "0 4px 18px rgba(0,0,0,0.85)",
              }}
            >
              {timeline.channel || "HISTORY UNFOLDED"}
            </div>
            <div
              style={{
                marginTop: 14,
                height: 2,
                width: 180,
                backgroundColor: "#d4a853",
              }}
            />
            <div
              style={{
                marginTop: 18,
                fontFamily: "Georgia, 'Times New Roman', serif",
                fontSize: 22,
                color: "#dfd0b3",
                lineHeight: 1.5,
              }}
            >
              Subscribe for more deep-dive historical documentaries.
            </div>
          </div>
        </AbsoluteFill>
      )}

      {/* Clean Punctuated 2-Line Documentary Subtitles */}
      {activeSubtitle && !inOutro && (
        <div
          style={{
            position: "absolute",
            bottom: 46,
            left: "50%",
            transform: "translateX(-50%)",
            maxWidth: 1380,
            padding: "10px 24px",
            backgroundColor: "rgba(12, 9, 5, 0.78)",
            borderRadius: 6,
            textAlign: "center",
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              fontFamily: "Georgia, 'Times New Roman', serif",
              fontSize: 34,
              lineHeight: 1.35,
              color: "#f8f2e6",
              whiteSpace: "pre-line",
              textShadow: "0 2px 8px rgba(0,0,0,0.95)",
            }}
          >
            {activeSubtitle.text}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

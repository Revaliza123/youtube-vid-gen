import React from "react";
import { AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame } from "remotion";
import { EpicBeat, EpicTimeline } from "./types";
import { EpicMap } from "./Map";
import { EpicDiorama, EpicPainting } from "./Painting";
import { EpicArtefact } from "./Artefact";
import { EpicCard } from "./Cards";
import { Overlays, Subtitles } from "./Overlays";
import { ensureFonts } from "./fonts";
import { clamp01, PALETTE } from "./util";

/** frames two neighbouring beats overlap for a crossfade */
const XFADE = 12;
/** frames of black on each side of a dip (chapter / title cards) */
const DIP = 10;

const BeatBody: React.FC<{ beat: EpicBeat; dur: number; base: string }> = ({ beat, dur, base }) => {
  switch (beat.type) {
    case "MAP":
      return beat.map ? <EpicMap spec={beat.map} dur={dur} /> : null;
    case "PAINTING":
      return beat.painting ? <EpicPainting spec={beat.painting} dur={dur} base={base} id={beat.id} /> : null;
    case "DIORAMA":
      return beat.diorama ? <EpicDiorama spec={beat.diorama} dur={dur} base={base} id={beat.id} /> : null;
    case "ARTEFACT":
      return beat.artefact ? <EpicArtefact spec={beat.artefact} dur={dur} base={base} /> : null;
    case "CARD":
      return beat.card ? <EpicCard spec={beat.card} dur={dur} base={base} /> : null;
    default:
      return null;
  }
};

/** Opacity envelope for one beat inside its own Sequence (frame 0 = sequence start, including the crossfade lead). */
const BeatShell: React.FC<{ beat: EpicBeat; lead: number; tail: number; dipIn: boolean; dipOut: boolean; base: string }> = ({
  beat,
  lead,
  tail,
  dipIn,
  dipOut,
  base,
}) => {
  const f = useCurrentFrame();
  const total = lead + beat.dur + tail;
  let op = 1;
  if (dipIn) op = Math.min(op, clamp01(f / DIP));
  else if (lead > 0) op = Math.min(op, clamp01(f / lead));
  if (dipOut) op = Math.min(op, clamp01((total - f) / DIP));
  // a crossfade only fades the incoming beat in; the outgoing one stays opaque underneath
  return (
    <AbsoluteFill style={{ opacity: op }}>
      <BeatBody beat={beat} dur={total} base={base} />
      {beat.overlays && beat.overlays.length > 0 ? <Overlays items={beat.overlays} dur={total} /> : null}
    </AbsoluteFill>
  );
};

const Grain: React.FC = () => {
  const f = useCurrentFrame();
  const i = Math.floor(f / 2) % 4;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <Img
        src={staticFile(`epic/grain${i}.png`)}
        style={{ width: "100%", height: "100%", objectFit: "cover", mixBlendMode: "overlay", opacity: 0.22 }}
      />
      <AbsoluteFill
        style={{ background: "radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 58%, rgba(8,5,2,0.55) 100%)" }}
      />
    </AbsoluteFill>
  );
};

export const EpicDoc: React.FC<{ timeline: EpicTimeline }> = ({ timeline }) => {
  ensureFonts();
  const base = timeline.assetsBase;
  const beats = timeline.beats;
  return (
    <AbsoluteFill style={{ background: PALETTE.night }}>
      {beats.map((b, i) => {
        const next = beats[i + 1];
        const dipIn = b.transitionIn === "dip" || i === 0;
        const nextDip = !next || next.transitionIn === "dip";
        const fadeIn = !dipIn && b.transitionIn !== "cut";
        const lead = fadeIn ? Math.min(XFADE, b.from) : 0;
        // the outgoing beat keeps playing under the incoming crossfade
        const nextFades = next && next.transitionIn !== "cut" && next.transitionIn !== "dip";
        const tail = nextFades ? XFADE : 0;
        return (
          <Sequence key={b.id} from={b.from - lead} durationInFrames={lead + b.dur + tail} name={`${b.id} ${b.type}`}>
            <BeatShell beat={b} lead={lead} tail={tail} dipIn={dipIn} dipOut={nextDip} base={base} />
          </Sequence>
        );
      })}
      {timeline.look !== "light" ? <Grain /> : null}
      {timeline.showSubtitles && timeline.subtitles ? <Subtitles subs={timeline.subtitles} /> : null}
    </AbsoluteFill>
  );
};

import React from "react";
import { Composition } from "remotion";
import { Documentary, TimelineData } from "./Documentary";
import timelineRaw from "./data/timeline.json";
import manifestRaw from "./data/media_manifest.json";

const timeline = timelineRaw as TimelineData;
const mediaManifest = manifestRaw as Record<string, string[]>;

export const RemotionRoot: React.FC = () => {
  const fps = 30;
  const durationInFrames = Math.ceil((timeline.totalDuration + 1.0) * fps);

  return (
    <Composition
      id="IndianHistoryDoc"
      component={Documentary}
      durationInFrames={durationInFrames}
      fps={fps}
      width={1920}
      height={1080}
      defaultProps={{
        timeline,
        mediaManifest,
      }}
    />
  );
};

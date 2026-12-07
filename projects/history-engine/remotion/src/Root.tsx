import React from "react";
import { Composition } from "remotion";
import { Documentary } from "./Documentary";
import { DocumentaryProps, Shot, TimelineData } from "./types";
import timelineRaw from "./data/timeline.json";
import shotsRaw from "./data/shot_list.json";

const defaultTimeline = timelineRaw as TimelineData;
const defaultShots = shotsRaw as Shot[];

export const RemotionRoot: React.FC = () => {
  const fps = 30;
  const durationInFrames = Math.max(
    1,
    Math.ceil((defaultTimeline.totalDuration || 10) * fps)
  );

  return (
    <Composition
      id="HistoryUnfoldedDoc"
      component={Documentary as unknown as React.FC<Record<string, unknown>>}
      durationInFrames={durationInFrames}
      fps={fps}
      width={1920}
      height={1080}
      defaultProps={{
        timeline: defaultTimeline,
        shots: defaultShots,
      }}
      calculateMetadata={({ props }) => {
        const tl = (props as unknown as DocumentaryProps).timeline;
        const totalSec = tl?.totalDuration || 10;
        return {
          durationInFrames: Math.max(1, Math.ceil(totalSec * fps)),
          fps,
          width: 1920,
          height: 1080,
        };
      }}
    />
  );
};

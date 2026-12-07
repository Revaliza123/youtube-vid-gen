import React from "react";
import { Composition } from "remotion";
import { Documentary, Shot, TimelineData } from "./Documentary";
import timelineRaw from "./data/timeline.json";
import shotsRaw from "./data/shot_list.json";

const timeline = timelineRaw as TimelineData;
const shots = shotsRaw as Shot[];

export const RemotionRoot: React.FC = () => {
  const fps = 30;
  const durationInFrames = Math.ceil(timeline.totalDuration * fps);

  return (
    <Composition
      id="BronzeAgeCollapseDoc"
      component={Documentary}
      durationInFrames={durationInFrames}
      fps={fps}
      width={1920}
      height={1080}
      defaultProps={{
        timeline,
        shots,
      }}
    />
  );
};

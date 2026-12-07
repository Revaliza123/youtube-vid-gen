export type MediaType = "video" | "3d" | "image";

export type ColorGradePreset =
  | "archival_warm"
  | "naval_steel"
  | "sepia_classic"
  | "neutral_cinematic";

export interface Beat {
  id: string;
  section: string;
  caption: string;
  outro?: boolean;
  startTime: number;
  endTime: number;
  duration: number;
}

export interface ThreeDLocationPin {
  name: string;
  x: number; // -5 to 5
  z: number; // -3 to 3
  highlight?: boolean;
  subtitle?: string;
}

export interface ThreeDRoute {
  from: [number, number]; // [x, z]
  to: [number, number];
  color?: string;
}

export interface ThreeDTimelineEvent {
  year: string;
  title: string;
  detail?: string;
}

export interface ThreeDComparisonItem {
  label: string;
  value: number;
  unit?: string;
  color?: string;
}

export interface ThreeDScenePropsData {
  title?: string;
  subtitle?: string;
  eraLabel?: string;
  accentColor?: string;
  // For 3d_tactical_map
  pins?: ThreeDLocationPin[];
  routes?: ThreeDRoute[];
  oceanTheme?: boolean;
  // For 3d_naval_fleet
  shipCount?: number;
  fleetName?: string;
  seaState?: "calm" | "choppy" | "storm";
  // For 3d_timeline_corridor
  events?: ThreeDTimelineEvent[];
  // For 3d_document_artifact
  documentTitle?: string;
  documentQuote?: string;
  documentDate?: string;
  // For 3d_force_comparison
  items?: ThreeDComparisonItem[];
}

export interface Shot {
  start: number;
  end: number;
  mediaType: MediaType;
  file?: string;
  beatId: string;
  key: string;
  sourceLabel?: string;
  subjectCaption?: string;
  videoStartSec?: number;
  playbackRate?: number;
  grade?: ColorGradePreset;
  threeDScene?:
    | "3d_tactical_map"
    | "3d_naval_fleet"
    | "3d_timeline_corridor"
    | "3d_document_artifact"
    | "3d_force_comparison";
  threeDProps?: ThreeDScenePropsData;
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
  grade?: ColorGradePreset;
  beats: Beat[];
  subtitles: SubtitleCue[];
}

export interface DocumentaryProps {
  timeline: TimelineData;
  shots: Shot[];
}

// Data contract for the "epic" renderer (History Unfolded standard v2).
// Produced by engine/build_epic.py from a standard shot list + narration timings.

export type LonLat = [number, number];

export type BeatType = "MAP" | "PAINTING" | "DIORAMA" | "ARTEFACT" | "CARD";

export type Particle = "dust" | "embers" | "smoke" | "fog" | "rain" | "sparks";

export type Move =
  | "push_in"
  | "pull_out"
  | "pan_left"
  | "pan_right"
  | "pan_up"
  | "pan_down"
  | "drift"
  | "hold";

export interface Overlay {
  kind: "DATE" | "NAMEPLATE" | "NUMBER" | "CAPTION";
  text: string;
  sub?: string;
  /** fraction of the beat when the overlay appears (default 0.08) */
  at?: number;
}

/* ------------------------------- MAP -------------------------------- */

export interface CameraKey {
  /** fraction of beat 0..1 */
  t: number;
  center: LonLat;
  /** degrees of longitude visible across the frame */
  span: number;
}

export type MapLayer =
  | { type: "label"; at: LonLat; text: string; t?: number; size?: number; color?: string; style?: "site" | "region" | "sea" | "gold"; dx?: number; dy?: number }
  | { type: "pin"; at: LonLat; text?: string; t?: number; color?: string; dx?: number; dy?: number; fade?: number }
  | { type: "dots"; points: { at: LonLat; text?: string; dx?: number; dy?: number }[]; t?: number; stagger?: number; color?: string; grey?: number; slideTo?: LonLat; slideAt?: number; labels?: boolean }
  | { type: "route"; path: LonLat[]; t?: number; t1?: number; dashed?: boolean; color?: string; width?: number; label?: string; arrow?: boolean; fadeAt?: number; endText?: string; traveller?: Icon; curve?: number }
  | { type: "territory"; polygon: LonLat[]; t?: number; t1?: number; color?: string; opacity?: number; label?: string; growFrom?: LonLat; clipLand?: boolean }
  | { type: "glow"; at: LonLat; t?: number; color?: string; radius?: number; pulse?: boolean; dim?: number; flicker?: boolean }
  | { type: "icon"; icon: Icon; at: LonLat; t?: number; size?: number; stack?: number; spin?: boolean }
  | { type: "fires"; points: LonLat[]; t?: number; stagger?: number }
  | { type: "darken"; t?: number; t1?: number; amount?: number; keep?: LonLat; keepRadius?: number };

export type Icon = "tablet" | "seal" | "envelope" | "key" | "fire" | "question" | "boat" | "disc";

export interface MapSpec {
  camera: CameraKey[];
  layers: MapLayer[];
  /** 0..1 rivers detail */
  rivers?: number;
}

/* ------------------------------ IMAGES ------------------------------ */

export interface PaintingSpec {
  image: string;
  move?: Move;
  focus?: [number, number];
  particles?: Particle[];
  strength?: number;
}

export interface DioramaSpec extends PaintingSpec {
  glide?: "orbit_left" | "orbit_right" | "forward" | "crane_down";
}

/** Procedural stand-in drawn in code when no licensed photo is available (labelled as an illustration on screen). */
export type ArtefactRender =
  | { kind: "tablet"; script: "linb" | "lina"; lines: string[]; shape?: "leaf" | "page"; tint?: "warm" | "cold"; underline?: number }
  | { kind: "seal"; animal?: "bull" | "elephant" | "tiger" | "none"; signs?: string[]; highlight?: number[] }
  | { kind: "disc" };

export interface ArtefactImage {
  src?: string | null;
  title: string;
  museum?: string;
  credit?: string;
  licence?: string;
  rights?: "ok" | "check" | "missing";
  focus?: [number, number];
  render?: ArtefactRender;
  /** search terms the engine uses to fetch an openly licensed photo (engine/fetch_artefacts.py) */
  query?: string;
}

export interface ArtefactSpec {
  /** one or more photos; several = hard-cut montage */
  images: ArtefactImage[];
  move?: Move;
  light?: "raking" | "sweep" | "rim" | "warm_to_cold" | "none";
  marks?: { kind: "circle" | "underline" | "arrow_rtl" | "highlight"; x: number; y: number; w?: number; h?: number; t?: number; label?: string }[];
  captions?: string[];
  fadeToBlack?: boolean;
}

/* ------------------------------- CARDS ------------------------------ */

export type CardSpec =
  | { kind: "title"; title: string; subtitle?: string }
  | { kind: "chapter"; numeral: string; title: string }
  | { kind: "quote"; lines: string[]; attribution: string; translation?: string[]; style?: "voice" | "inscription" }
  | { kind: "number"; value: number; prefix?: string; suffix?: string; label: string; backdrop?: "cards" | "seals" | "none"; decimals?: number }
  | { kind: "text"; text: string; stamp?: string; sub?: string }
  | { kind: "table"; columns: string[]; rows: { label: string; cells: string[] }[] }
  | { kind: "signgroups"; script: "linb" | "lina"; groups: { glyphs: string; translit: string; highlightFrom?: number }[]; caption?: string }
  | { kind: "signpairs"; pairs: { a: string; b: string; value: string }[]; leftLabel: string; rightLabel: string }
  | { kind: "grid"; rows: string[]; cols: string[]; fill?: { r: number; c: number; glyph: string; value: string }[]; fillAt?: number; greek?: string[] }
  | { kind: "options"; options: string[]; title?: string; glyphs?: string }
  | { kind: "bars"; glyphs: string[]; values: number[]; caption?: string }
  | { kind: "scale"; left: string; right: string; markers: { label: string; pos: number; highlight?: boolean }[]; band?: [number, number]; caption?: string }
  | { kind: "links"; pairs: { from: string; to: string; glow?: number[] }[]; caption?: string }
  | { kind: "slots"; count: number; label: string; glyphs?: string }
  | { kind: "morph"; stages: string[] }
  | { kind: "imagepair"; left: ArtefactImage; right: ArtefactImage; leftLabel: string; rightLabel: string }
  | { kind: "syllables"; image?: ArtefactImage; syllables: string[]; glyphs?: string; script?: "lina" | "linb" }
  | { kind: "journal"; journal: string; year: string; title?: string; authors?: string }
  | { kind: "endscreen"; tiles: string[]; channel: string };

/* ------------------------------- BEATS ------------------------------ */

export interface EpicBeat {
  id: string;
  type: BeatType;
  /** start frame */
  from: number;
  /** length in frames (without transition overlap) */
  dur: number;
  chapter: number;
  transitionIn?: "cut" | "fade" | "dip";
  map?: MapSpec;
  painting?: PaintingSpec;
  diorama?: DioramaSpec;
  artefact?: ArtefactSpec;
  card?: CardSpec;
  overlays?: Overlay[];
}

export interface EpicSubtitle {
  from: number;
  to: number;
  text: string;
}

export interface EpicTimeline {
  title: string;
  channel: string;
  fps: number;
  width: number;
  height: number;
  durationInFrames: number;
  /** folder under public/ that holds this video's assets */
  assetsBase: string;
  beats: EpicBeat[];
  subtitles?: EpicSubtitle[];
  showSubtitles?: boolean;
  /** "light" adds no grain/vignette; "full" is the default look */
  look?: "full" | "light";
}

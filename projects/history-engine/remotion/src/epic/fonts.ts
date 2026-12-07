import "@fontsource/eb-garamond/400.css";
import "@fontsource/eb-garamond/500.css";
import "@fontsource/eb-garamond/400-italic.css";
import "@fontsource/eb-garamond/600.css";
import "@fontsource/cinzel/400.css";
import "@fontsource/cinzel/600.css";
import "@fontsource/im-fell-english/400.css";
import "@fontsource/im-fell-english/400-italic.css";
import "@fontsource/noto-sans-linear-a/400.css";
import "@fontsource/noto-sans-linear-b/400.css";
import { continueRender, delayRender } from "remotion";

let started = false;

/** Make sure every font face (including the Linear A/B unicode ranges) is loaded before frames are captured. */
export function ensureFonts() {
  if (started || typeof document === "undefined") return;
  started = true;
  const handle = delayRender("epic fonts");
  const probes = [
    "400 40px 'EB Garamond'",
    "500 40px 'EB Garamond'",
    "600 40px 'EB Garamond'",
    "italic 400 40px 'EB Garamond'",
    "400 40px 'Cinzel'",
    "600 40px 'Cinzel'",
    "400 40px 'IM Fell English'",
    "italic 400 40px 'IM Fell English'",
  ];
  Promise.all([
    ...probes.map((p) => document.fonts.load(p, "Aa")),
    document.fonts.load("400 40px 'Noto Sans Linear B'", "\u{10012}\u{1001C}"),
    document.fonts.load("400 40px 'Noto Sans Linear A'", "\u{10642}\u{10601}"),
  ])
    .then(() => document.fonts.ready)
    .then(() => continueRender(handle))
    .catch(() => continueRender(handle));
}

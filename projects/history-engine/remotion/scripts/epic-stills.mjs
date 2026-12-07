// Render a few stills of the EpicDoc composition without rendering video.
// node scripts/epic-stills.mjs <timeline.json> <outDir> <frame|beatId[:frac]> ...
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
import path from "node:path";

const [, , tlPath, outDir, ...targets] = process.argv;
const timeline = JSON.parse(fs.readFileSync(tlPath, "utf8"));
fs.mkdirSync(outDir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), publicDir: path.resolve("public") });
const inputProps = { timeline };
const composition = await selectComposition({ serveUrl, id: "EpicDoc", inputProps });
const scale = Number(process.env.SCALE ?? 0.5);
for (const t of targets) {
  let frame = Number(t);
  if (Number.isNaN(frame)) {
    const [id, frac] = t.split(":");
    const b = timeline.beats.find((x) => x.id === id);
    if (!b) { console.error("no beat", id); continue; }
    frame = Math.round(b.from + b.dur * Number(frac ?? 0.6));
  }
  const output = path.join(outDir, `${t.replace(/[:/]/g, "_")}.jpg`);
  const t0 = Date.now();
  await renderStill({ composition, serveUrl, output, frame, inputProps, imageFormat: "jpeg", jpegQuality: 85, scale, timeoutInMilliseconds: 120000 });
  console.log(output, frame, `${((Date.now() - t0) / 1000).toFixed(1)}s`);
}

import React from "react";
import { renderToString } from "react-dom/server";
import fs from "node:fs";
import path from "node:path";
import { FrameProvider } from "remotion";
import { EpicDoc } from "../../src/epic/EpicDoc";
import { primeGeo } from "../../src/epic/geo";
import type { EpicTimeline } from "../../src/epic/types";

const [tlPath, fracArg] = process.argv.slice(2);
const pub = path.resolve("public");
const geo = (n: string) => JSON.parse(fs.readFileSync(path.join(pub, "geo", `${n}.json`), "utf8"));
primeGeo({ land: geo("land"), landHi: geo("land_hi"), rivers: geo("rivers"), lakes: geo("lakes") });
const tl: EpicTimeline = JSON.parse(fs.readFileSync(tlPath, "utf8"));
const fracs = (fracArg ?? "0.02,0.3,0.6,0.97").split(",").map(Number);
const missing = new Set<string>();
let errors = 0;
let n = 0;
for (const b of tl.beats) {
  for (const fr of fracs) {
    const frame = Math.min(tl.durationInFrames - 1, Math.round(b.from + b.dur * fr));
    try {
      const html = renderToString(
        <FrameProvider value={frame}>
          <EpicDoc timeline={tl} />
        </FrameProvider>,
      );
      n++;
      if (html.includes("NaN")) {
        errors++;
        const i = html.indexOf("NaN");
        console.log(`NaN  ${b.id} f${frame}: …${html.slice(Math.max(0, i - 160), i + 20)}`);
      }
      for (const m of html.matchAll(/\/public\/([^"')]+\.(?:jpg|jpeg|png))/g)) {
        if (!fs.existsSync(path.join(pub, m[1]))) missing.add(m[1]);
      }
    } catch (e) {
      errors++;
      console.log(`ERR  ${b.id} (${b.type}) f${frame}: ${(e as Error).message}`);
    }
  }
}
console.log(`${n} frames rendered, ${errors} problems`);
if (missing.size) console.log("missing files:", [...missing].join(", "));
process.exit(errors ? 1 : 0);

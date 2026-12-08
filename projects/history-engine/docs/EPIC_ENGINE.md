# EpicDoc engine (History Unfolded standard v2)

The epic renderer turns a **standard shot list** (beats of type MAP / PAINTING / DIORAMA / ARTEFACT / CARD,
see `STANDARD_V2.md`) plus narration timings into a 1080p documentary in the Epic History style.
Everything visual is drawn by code in Remotion (DOM + SVG, no WebGL), so it renders fast on a normal PC.

## Episode folder

```
projects/<episode>-doc/epic/
  shotlist.json        standard shot list (chapters[].beats[] or beats[])
  voice.json           narration: chunk URLs + per-line durations + which beat each line belongs to
  beat_specs.py        maps (coordinates, camera, layers), cards, artefacts for every MAP/CARD/ARTEFACT beat
  assets/paintings/    <beat id>.jpg for every PAINTING / DIORAMA beat (git-ignored: keep them
                       outside git, e.g. a zip per episode, and unzip here before rendering)
  assets/remote_assets.json   music cue URLs (downloaded on first render)
  assets/artefacts/    museum photos found by epic-fetch + credits.json
  build/               generated: timeline.json, props.json, subtitles.srt, narration/music plans, rights_to_check.txt
```

## Commands (run inside `projects/history-engine`)

```
cd remotion && npm install && cd ..                      # once (or bun install)
python -m engine.cli epic-build  --project ../bronze-age-writing-doc     # timeline + subtitles
python -m engine.cli epic-fetch  --project ../bronze-age-writing-doc     # openly licensed artefact photos (Wikimedia Commons)
python -m engine.cli epic-render --project ../bronze-age-writing-doc --scale 0.5 --frames 0-1800   # 1-minute quick check
python -m engine.cli epic-render --project ../bronze-age-writing-doc     # full 1080p with narration + music
```

`epic-render` builds the timeline, renders the silent video, downloads narration and music once, mixes them
(narration placed line by line with the script's pauses, music cues ducked under the voice, mastered to
-14 LUFS / -1 dBTP) and writes `projects/<episode>-doc/output/<episode>.mp4` with an English subtitle track.
Add `--burn-subtitles` to draw subtitles into the picture, `--no-narration` for a music-only cut.

Preview in Remotion Studio: `cd remotion && npx remotion studio src/index.ts --props=../../<episode>-doc/epic/build/props.json`
then open the **EpicDoc** composition. Stills without a full render:
`node scripts/epic-stills.mjs ../../<episode>-doc/epic/build/timeline.json stills cold_open-001:0.9 ch1-023`.

## Checks without a browser

- `npm run epic-check -- ../../<episode>-doc/epic/build/timeline.json` renders every beat to HTML at five points and fails on errors, NaN values or missing image files.
- `python -m engine.epic_mapcheck <timeline.json> sheet.jpg` draws every map's framing and lists off-screen pins and labels.

## Rights

`build/rights_to_check.txt` lists every artefact image that is not cleared yet. `epic-fetch` only takes public
domain, CC0, CC BY and CC BY-SA files and writes `build/description_credits.txt` for the YouTube description.
Look over each pick before upload: search results can show the wrong object.


## Textures

`remotion/public/epic/` (parchment, paper, sea, clay, grain) is git-ignored. `epic-render` regenerates it
automatically on first run; `python -m engine.epic_textures` does the same by hand. The output is seeded, so
it is identical on every machine.

## Rendering without a browser (`engine/epic_py`)

Remotion needs Chrome. Where Chrome can't be installed (CI boxes, locked-down
servers), the same `build/timeline.json` can be rendered by a pure Python port
of EpicDoc (PIL + numpy + ffmpeg). It reproduces maps, paintings, dioramas,
artefacts, every card kind, overlays, grain and vignette, and encodes in
parallel chunks that are cached, so a re-run only renders missing chunks.

```bash
cd projects/history-engine
# one still
python -m engine.epic_py.render ../<episode>/epic --still 1200 --out still.png
# first minute, half size
python -m engine.epic_py.render ../<episode>/epic --scale 0.5 --end 1800 --out preview.mp4
# full video (music + narration if the voice files are on disk)
python -m engine.epic_py.render ../<episode>/epic --narration --out final.mp4
```

Speed is about 0.6 s per 1080p frame per core. Remotion stays the reference
renderer; use this one when a browser isn't available.

# PRODUCTION RULES FOR HISTORY UNFOLDED VIDEOS

## 0. DURATION & FORMAT (LONG-FORM YOUTUBE)
- Target duration: **8 to 25 minutes** (`480` to `1500` seconds), including the 20-second outro.
- Script word count guide: **1,200 to 3,400 words** (~135–145 WPM with natural documentary pauses).
- Resolution & frame rate: **1920x1080 (16:9), 30 fps**, H.264 MP4.

## 1. VISUAL SYSTEM (STANDARD v2, EPIC-HISTORY STYLE)
v2 replaces the old "55% stock video" rule: stock clips rarely showed the right subject (wrong city,
wrong century, modern objects). Every beat is now one of five asset types, rendered by the EpicDoc
composition (`projects/history-engine/remotion/src/epic/`) from the standard shot list:
- **MAP (≈35–45%)**: aged parchment over real Natural Earth geography, serif labels, one muted colour
  per faction, animated pins, dots, routes, territories, fire icons, date label. Drawn in code, never by an image AI.
- **LIVING PAINTING (≈30–40%)**: painterly (not photoreal) image with 2.5D push/pan, a separate foreground
  plane and particles (dust, embers, smoke, fog, rain).
- **3D DIORAMA (≈10–20%)**: aerial "living tabletop" image with tilt, glide and tilt-shift depth.
- **REAL ARTEFACT (≈5–15%)**: openly licensed museum photo with Ken Burns and raking light, credited on
  screen. Until a cleared photo exists, a code-drawn stand-in (Linear A/B tablet, Indus seal, Phaistos disc)
  labelled "illustration" or a "photo pending" plate is shown. Never ship an unlicensed photo.
- **TYPOGRAPHY CARD**: title, chapter, quote, number, comparison table, sign diagrams, end screen,
  on dark parchment with a thin gold frame.
- Nothing static: every beat moves. Crossfades between beats, dip-to-black around chapter cards, film grain + vignette.
- No readable text inside AI images; all text is added by the renderer.

## 2. AUDIO
- Final mix: integrated loudness **-14 LUFS**, true peak no higher than **-1.0 dBTP**. Measure it and report the numbers before export.
- Narration is always the loudest layer. Duck background music **18 to 24 dB** under the voice and let it rise only in pauses and section transitions.
- No silence or black frames at the start. The first frame must already show the hook visual, with narration starting within **0.5 seconds**.

## 3. VISUALS MUST MATCH THE SENTENCE
- Build a **shot list** before rendering: map every narration beat/sentence to a subject-matched visual and its source.
- When a sentence names a specific ship, base, harbor, person, place, object, or event, show that exact subject (video first, 3D second, still image last).
- Keep every visual in the same era as the narration. Avoid modern objects, signs, tourists, or watermarks in sections about historical periods.

## 4. MAPS
- Every map must reflect the territory, routes and era the narration describes (coordinates in the episode's `beat_specs.py`).
- Check framing before rendering: `python -m engine.epic_mapcheck <timeline.json> <sheet.jpg>` lists any pin or label that ends up off screen.
- No modern borders or UI labels; serif labels only.

## 5. PEOPLE AND PORTRAITS
- Only show a real person when their identity is verified and they are the person named in that sentence. Add a `subjectCaption` with their name and dates.
- Never use a random or unidentified portrait as filler.
- For historical figures with no photographs, use paintings, statues, or 3D silhouettes, labelled as artistic depictions.

## 6. ON-SCREEN TEXT
- Avoid footage or images containing watermarks, stock logos, timestamps, or distracting overlaid text.
- Date/location captions: small antique-gold serif, top-left, shown at the start of each section.

## 7. MEDIA RIGHTS AND CREDITS
- Use only Public Domain, Creative Commons, Pexels/Pixabay free-license footage, or original 3D animations.
- Save every source in `output/sources.csv` with columns: `timestamp, description, URL, author, license`.
- Generate a ready-to-paste credits section inside `output/description.txt`.

## 8. SUBTITLES
- Keep full punctuation from the script: full stops, commas, capital letters at the start of sentences.
- At most 2 lines and ~42 characters per line. Split at natural phrase breaks, never in the middle of a name or number.
- Export `output/subtitles.srt` for YouTube closed captions.

## 9. CHAPTERS AND DESCRIPTION
- Produce `output/chapters.txt` starting at `0:00`, with every chapter at least 10 seconds long.
- Produce `output/description.txt`: summary, chapters, archival/visual credits, 3 hashtags. No emojis or icons.

## 10. ENDING AND END SCREEN
- Reserve the last **20 seconds** for a calm History Unfolded outro: logo on the left, empty center and right for YouTube end-screen elements.
- No black frames at the end.

## 11. THUMBNAIL
- Make **3 variants** for YouTube's Test & Compare: different main visual or text, same gold-serif style.
- Text no longer than **4 words**, readable at mobile size.

## 12. QUALITY CHECK BEFORE DELIVERY
- Run `python projects/history-engine/engine/cli.py qc --project projects/<slug>` before delivery.
- Verify: duration is **8:00–25:00**, video ratio **>= 55%**, still-image ratio **<= 25%**, resolution **1920x1080**, loudness **-14 LUFS / <= -1.0 dBTP**, zero black frames, and inspect both `contact_sheet_chapters.png` and `contact_sheet_20s.png`.

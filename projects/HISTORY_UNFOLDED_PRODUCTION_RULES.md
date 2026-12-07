# PRODUCTION RULES FOR HISTORY UNFOLDED VIDEOS

## 0. DURATION & FORMAT (LONG-FORM YOUTUBE)
- Target duration: **8 to 25 minutes** (`480` to `1500` seconds), including the 20-second outro.
- Script word count guide: **1,200 to 3,400 words** (~135–145 WPM with natural documentary pauses).
- Resolution & frame rate: **1920x1080 (16:9), 30 fps**, H.264 MP4.

## 1. VISUAL HIERARCHY & MIX (VIDEO-DOMINATED DOCUMENTARY)
History Unfolded episodes must feel like real cinematic documentaries, NOT still-image slideshows:
- **60–75% Real Documentary & Archival Video Footage (Minimum 55%)**:
  - Prioritize moving video clips that directly depict what the narration is describing (e.g., for Indonesian Navy history: real warships at sea, naval bases, historical harbors/ports, maritime patrols, archival newsreels).
  - Source from Wikimedia Commons Video (`filetype:video`), Internet Archive (`mediatype:movies`), Pexels Video, Pixabay Video, or verified Public Domain / Creative Commons archival footage.
  - Pre-trim and normalize every clip to 1920x1080, 30 fps, H.264, muted, and match the episode's color grade (`archival_warm`, `naval_steel`, `sepia_classic`, or `neutral_cinematic`).
- **15–30% Smooth 3D Animations (WebGL Three.js)**:
  - Use smooth, data-driven 3D animations whenever archival video does not exist for a subject, or to explain geography, naval/military formations, timelines, treaties, or force comparisons:
    - `3d_tactical_map` (3D elevated map with animated sea/land routes & glowing pins)
    - `3d_naval_fleet` (3D warships sailing in formation on animated ocean)
    - `3d_timeline_corridor` (smooth 3D camera flythrough across chronological milestones)
    - `3d_document_artifact` (3D archival document/treaty showcase with quote callout)
    - `3d_force_comparison` (3D animated scale/strength comparison bars)
- **At Most 10–20% Still Images (Hard Cap 25%)**:
  - Use still photographs, paintings, or museum artifacts ONLY when neither video footage nor a 3D scene fits (e.g., verified portraits of historical leaders, primary inscriptions, rare archival photos).
  - Never leave a still image on screen longer than **8 seconds**; always apply slow Ken Burns motion.

## 2. AUDIO
- Final mix: integrated loudness **-14 LUFS**, true peak no higher than **-1.0 dBTP**. Measure it and report the numbers before export.
- Narration is always the loudest layer. Duck background music **18 to 24 dB** under the voice and let it rise only in pauses and section transitions.
- No silence or black frames at the start. The first frame must already show the hook visual, with narration starting within **0.5 seconds**.

## 3. VISUALS MUST MATCH THE SENTENCE
- Build a **shot list** before rendering: map every narration beat/sentence to a subject-matched visual and its source.
- When a sentence names a specific ship, base, harbor, person, place, object, or event, show that exact subject (video first, 3D second, still image last).
- Keep every visual in the same era as the narration. Avoid modern objects, signs, tourists, or watermarks in sections about historical periods.

## 4. MAPS
- Every map must accurately reflect the territory, sea lanes, bases, and era the narration describes.
- Prefer `3d_tactical_map` with smooth orbital camera motion and clean gold-serif labels.
- No maps with clashing modern UI labels or unreadable foreign-language text.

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

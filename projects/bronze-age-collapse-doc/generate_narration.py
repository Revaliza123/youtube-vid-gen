import asyncio
import json
import re
import subprocess
from pathlib import Path

# pyrefly: ignore[missing-import]
import edge_tts
# pyrefly: ignore[missing-import]
import imageio_ffmpeg

BASE_DIR = Path(__file__).resolve().parent
SCRIPT_PATH = BASE_DIR / "script_beats.json"
NARRATION_DIR = BASE_DIR / "assets" / "narration"
OUTPUT_DIR = BASE_DIR / "output"
TIMELINE_PATH = BASE_DIR / "timeline.json"

VOICE = "en-US-AndrewNeural"
RATE = "-8%"
PITCH = "-2Hz"


def get_audio_duration(ffmpeg_exe: str, audio_path: Path) -> float:
    proc = subprocess.run(
        [ffmpeg_exe, "-i", str(audio_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", proc.stderr)
    if not match:
        raise RuntimeError(f"Could not parse duration for {audio_path}: {proc.stderr}")
    h, m, s = match.groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def format_srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    hrs = ms // 3_600_000
    ms %= 3_600_000
    mins = ms // 60_000
    ms %= 60_000
    secs = ms // 1000
    ms %= 1000
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def format_chapter_time(seconds: float) -> str:
    total_sec = int(round(seconds))
    mins = total_sec // 60
    secs = total_sec % 60
    return f"{mins}:{secs:02d}"


def align_punctuation(orig_text: str, word_events: list[dict]) -> list[dict]:
    """Map edge-tts WordBoundary timings onto original punctuated tokens."""
    orig_tokens = orig_text.split()
    aligned = []
    ev_idx = 0
    n_ev = len(word_events)

    for tok in orig_tokens:
        clean_tok = re.sub(r"[^\w]", "", tok.lower())
        if ev_idx < n_ev:
            start_ev = word_events[ev_idx]
            end_ev = start_ev
            # Handle hyphenated or multi-part tokens (e.g. "brother-in-law", "Indo-European")
            combined = re.sub(r"[^\w]", "", start_ev["text"].lower())
            ev_idx += 1
            while ev_idx < n_ev and len(combined) < len(clean_tok) and clean_tok.startswith(combined):
                end_ev = word_events[ev_idx]
                combined += re.sub(r"[^\w]", "", end_ev["text"].lower())
                ev_idx += 1

            aligned.append(
                {
                    "text": tok,
                    "offset": start_ev["offset"],
                    "end_offset": end_ev["offset"] + end_ev["duration"],
                }
            )
        else:
            prev_end = aligned[-1]["end_offset"] if aligned else 0
            aligned.append({"text": tok, "offset": prev_end, "end_offset": prev_end + 2_000_000})
    return aligned


def split_sentences(aligned_tokens: list[dict], time_offset: float) -> list[dict]:
    """Group aligned tokens into sentences with exact start/end timestamps."""
    sentences = []
    cur = []
    for tok in aligned_tokens:
        cur.append(tok)
        if tok["text"].endswith((".", "!", "?", '."', '?"')):
            start_s = time_offset + cur[0]["offset"] / 10_000_000.0
            end_s = time_offset + cur[-1]["end_offset"] / 10_000_000.0
            sentences.append(
                {
                    "text": " ".join(t["text"] for t in cur),
                    "start": round(start_s, 3),
                    "end": round(end_s, 3),
                }
            )
            cur = []
    if cur:
        start_s = time_offset + cur[0]["offset"] / 10_000_000.0
        end_s = time_offset + cur[-1]["end_offset"] / 10_000_000.0
        sentences.append(
            {
                "text": " ".join(t["text"] for t in cur),
                "start": round(start_s, 3),
                "end": round(end_s, 3),
            }
        )
    return sentences


def build_subtitle_chunks(aligned_tokens: list[dict], time_offset: float) -> list[dict]:
    """Max 2 lines, ~42 chars per line, full punctuation, natural phrase breaks."""
    chunks = []
    cur_words = []
    cur_len = 0
    max_total_chars = 80

    for tok in aligned_tokens:
        w = tok["text"]
        added = len(w) + (1 if cur_words else 0)
        should_break = False

        if cur_words and (cur_len + added > max_total_chars):
            should_break = True
        elif cur_words and cur_words[-1]["text"].endswith((".", "!", "?", '."')):
            should_break = True
        elif cur_words and cur_len >= 42 and cur_words[-1]["text"].endswith((",", ";", ":")):
            should_break = True

        if should_break:
            chunks.append(format_sub_chunk(cur_words, time_offset))
            cur_words = []
            cur_len = 0

        cur_words.append(tok)
        cur_len += added

    if cur_words:
        chunks.append(format_sub_chunk(cur_words, time_offset))
    return chunks


def format_sub_chunk(words: list[dict], time_offset: float) -> dict:
    # Balance into <=2 lines of <=42 chars each without splitting names/numbers
    tokens = [w["text"] for w in words]
    full = " ".join(tokens)
    if len(full) > 42 and len(tokens) > 2:
        # Find split index near midpoint, preferring after comma or before preposition
        mid = len(full) // 2
        best_idx = 1
        best_score = 999
        running = 0
        for i in range(1, len(tokens)):
            running += len(tokens[i - 1]) + (1 if i > 1 else 0)
            line1 = " ".join(tokens[:i])
            line2 = " ".join(tokens[i:])
            if len(line1) <= 44 and len(line2) <= 44:
                score = abs(running - mid)
                if tokens[i - 1].endswith((",", ";", ":")):
                    score -= 12
                if score < best_score:
                    best_score = score
                    best_idx = i
        text = " ".join(tokens[:best_idx]) + "\n" + " ".join(tokens[best_idx:])
    else:
        text = full

    start_s = time_offset + words[0]["offset"] / 10_000_000.0
    end_s = time_offset + words[-1]["end_offset"] / 10_000_000.0
    return {"start": round(start_s, 3), "end": round(end_s + 0.10, 3), "text": text}


async def generate_beat(beat: dict, ffmpeg_exe: str) -> tuple[Path, float, list[dict]]:
    out_mp3 = NARRATION_DIR / f"{beat['id']}.mp3"
    for attempt in range(4):
        try:
            communicate = edge_tts.Communicate(
                beat["text"],
                voice=VOICE,
                rate=RATE,
                pitch=PITCH,
                boundary="WordBoundary",
            )
            word_events = []
            audio_bytes = bytearray()

            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_bytes.extend(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    word_events.append(
                        {
                            "offset": chunk["offset"],
                            "duration": chunk["duration"],
                            "text": chunk["text"],
                        }
                    )

            out_mp3.write_bytes(bytes(audio_bytes))
            dur = get_audio_duration(ffmpeg_exe, out_mp3)
            return out_mp3, dur, word_events
        except Exception as exc:
            if attempt == 3:
                raise
            print(f"  Retry {attempt + 1} for {beat['id']} after error: {exc}")
            await asyncio.sleep(2.0 * (attempt + 1))


async def main():
    NARRATION_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    data = json.loads(SCRIPT_PATH.read_text(encoding="utf-8"))

    # Rule 1: Narration starts within 0.5 seconds (0.25s)
    current_time = 0.25
    timeline_beats = []
    all_subtitles = []
    all_sentences = []
    chapters = []
    seen_sections = set()
    total_words = 0

    for beat in data["beats"]:
        print(f"Generating {beat['id']}...")
        _, audio_dur, word_events = await generate_beat(beat, ffmpeg_exe)
        pause_after = float(beat.get("pauseAfter", 1.2))

        beat_start = current_time
        beat_end = beat_start + audio_dur + pause_after

        aligned = align_punctuation(beat["text"], word_events)
        subs = build_subtitle_chunks(aligned, beat_start)
        sents = split_sentences(aligned, beat_start)
        for s in sents:
            s["beatId"] = beat["id"]
            s["section"] = beat["section"]
        all_subtitles.extend(subs)
        all_sentences.extend(sents)
        total_words += len(beat["text"].split())

        if beat["section"] not in seen_sections:
            seen_sections.add(beat["section"])
            ch_time = 0.0 if len(chapters) == 0 else beat_start
            chapters.append(f"{format_chapter_time(ch_time)} {beat['section']}")

        timeline_beats.append(
            {
                "id": beat["id"],
                "section": beat["section"],
                "caption": beat.get("caption", ""),
                "titleCard": beat.get("titleCard", ""),
                "mapOverlay": beat.get("mapOverlay", ""),
                "outro": bool(beat.get("outro", False)),
                "swell": bool(beat.get("swell", False)),
                "text": beat["text"],
                "audioFile": f"assets/narration/{beat['id']}.mp3",
                "audioDuration": round(audio_dur, 3),
                "startTime": round(beat_start, 3),
                "endTime": round(beat_end, 3),
                "duration": round(beat_end - beat_start, 3),
            }
        )
        current_time = beat_end

    timeline = {
        "title": data["title"],
        "channel": data["channel"],
        "voice": VOICE,
        "totalWords": total_words,
        "totalDuration": round(current_time, 3),
        "beats": timeline_beats,
        "sentences": all_sentences,
        "subtitles": all_subtitles,
    }
    TIMELINE_PATH.write_text(json.dumps(timeline, indent=2), encoding="utf-8")

    # Export subtitles.srt
    srt_lines = []
    for idx, sub in enumerate(all_subtitles, start=1):
        srt_lines.append(str(idx))
        srt_lines.append(f"{format_srt_time(sub['start'])} --> {format_srt_time(sub['end'])}")
        srt_lines.append(sub["text"])
        srt_lines.append("")
    (OUTPUT_DIR / "subtitles.srt").write_text("\n".join(srt_lines), encoding="utf-8")

    # Export chapters.txt
    (OUTPUT_DIR / "chapters.txt").write_text("\n".join(chapters) + "\n", encoding="utf-8")

    print(
        f"Done! Duration: {current_time:.2f}s ({current_time/60:.2f} min), "
        f"{total_words} words, {len(all_sentences)} sentences, {len(all_subtitles)} subtitles, {len(chapters)} chapters."
    )


if __name__ == "__main__":
    asyncio.run(main())


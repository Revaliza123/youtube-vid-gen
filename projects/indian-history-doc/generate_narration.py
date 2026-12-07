import asyncio
import json
import os
import re
import subprocess
from pathlib import Path

import edge_tts
import imageio_ffmpeg

BASE_DIR = Path(__file__).resolve().parent
SCRIPT_PATH = BASE_DIR / "script_beats.json"
NARRATION_DIR = BASE_DIR / "assets" / "narration"
TIMELINE_PATH = BASE_DIR / "timeline.json"

VOICE = "en-US-AndrewNeural"
RATE = "-6%"
PITCH = "-2Hz"


def get_audio_duration(ffmpeg_exe: str, audio_path: Path) -> float:
    """Return duration in seconds using ffmpeg stderr output."""
    proc = subprocess.run(
        [ffmpeg_exe, "-i", str(audio_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", proc.stderr)
    if not match:
        raise RuntimeError(f"Could not parse duration for {audio_path}: {proc.stderr}")
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def build_subtitle_chunks(word_events: list[dict], time_offset: float) -> list[dict]:
    """Group word events into clean 1-2 line subtitle segments (max ~76 chars)."""
    chunks = []
    current_words = []
    current_len = 0
    max_chars = 76

    for ev in word_events:
        word = ev["text"]
        added_len = len(word) + (1 if current_words else 0)
        should_break = False

        if current_words and (current_len + added_len > max_chars):
            should_break = True
        elif current_words and len(current_words) >= 6 and current_words[-1]["text"].endswith((".", "!", "?", ";")):
            should_break = True

        if should_break:
            chunks.append(format_chunk(current_words, time_offset))
            current_words = []
            current_len = 0

        current_words.append(ev)
        current_len += added_len

    if current_words:
        chunks.append(format_chunk(current_words, time_offset))

    return chunks


def format_chunk(words: list[dict], time_offset: float) -> dict:
    text = " ".join(w["text"] for w in words)
    # Split into 2 balanced lines if > 40 chars
    if len(text) > 40:
        mid = len(text) // 2
        best_split = None
        best_dist = 999
        for i, ch in enumerate(text):
            if ch == " " and abs(i - mid) < best_dist:
                best_dist = abs(i - mid)
                best_split = i
        if best_split is not None:
            text = text[:best_split] + "\n" + text[best_split + 1 :]

    start_sec = time_offset + words[0]["offset"] / 10_000_000.0
    end_sec = time_offset + (words[-1]["offset"] + words[-1]["duration"]) / 10_000_000.0
    return {
        "start": round(start_sec, 3),
        "end": round(end_sec + 0.12, 3),
        "text": text,
    }


async def generate_beat(beat: dict, ffmpeg_exe: str) -> tuple[Path, float, list[dict]]:
    out_mp3 = NARRATION_DIR / f"{beat['id']}.mp3"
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
    duration = get_audio_duration(ffmpeg_exe, out_mp3)
    return out_mp3, duration, word_events


async def main():
    NARRATION_DIR.mkdir(parents=True, exist_ok=True)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    data = json.loads(SCRIPT_PATH.read_text(encoding="utf-8"))

    current_time = 0.6  # gentle 0.6s opening breath
    timeline_beats = []
    all_subtitles = []
    total_words = 0

    for beat in data["beats"]:
        print(f"Generating {beat['id']}...")
        mp3_path, audio_dur, word_events = await generate_beat(beat, ffmpeg_exe)
        pause_after = float(beat.get("pauseAfter", 1.2))

        beat_start = current_time
        narration_start = beat_start
        narration_end = narration_start + audio_dur
        beat_end = narration_end + pause_after

        subs = build_subtitle_chunks(word_events, narration_start)
        all_subtitles.extend(subs)
        total_words += len(beat["text"].split())

        timeline_beats.append(
            {
                "id": beat["id"],
                "section": beat["section"],
                "caption": beat.get("caption", ""),
                "titleCard": beat.get("titleCard", ""),
                "endCard": beat.get("endCard", ""),
                "mapOverlay": beat.get("mapOverlay", ""),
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
        "subtitles": all_subtitles,
    }
    TIMELINE_PATH.write_text(json.dumps(timeline, indent=2), encoding="utf-8")
    print(f"Done! Total duration: {current_time:.2f}s ({current_time/60:.2f} min), {total_words} words, {len(all_subtitles)} subtitle cues.")


if __name__ == "__main__":
    asyncio.run(main())

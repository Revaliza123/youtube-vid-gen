"""Generate Edge-TTS narration, word-level alignment, SRT subtitles, chapters, and duration check."""

from __future__ import annotations

import asyncio
import json
import re
import subprocess
from pathlib import Path

from .config import (
    MAX_DURATION_SEC,
    MIN_DURATION_SEC,
    OUTRO_DURATION_SEC,
    VOICE_PRESETS,
    get_ffmpeg_exe,
)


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
            combined = re.sub(r"[^\w]", "", start_ev["text"].lower())
            ev_idx += 1
            while (
                ev_idx < n_ev
                and len(combined) < len(clean_tok)
                and clean_tok.startswith(combined)
            ):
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
            aligned.append(
                {"text": tok, "offset": prev_end, "end_offset": prev_end + 2_000_000}
            )
    return aligned


def split_sentences(aligned_tokens: list[dict], time_offset: float) -> list[dict]:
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


def format_sub_chunk(words: list[dict], time_offset: float) -> dict:
    start_s = time_offset + words[0]["offset"] / 10_000_000.0
    end_s = time_offset + words[-1]["end_offset"] / 10_000_000.0
    raw = " ".join(w["text"] for w in words)
    if len(raw) <= 42:
        formatted = raw
    else:
        mid = len(raw) // 2
        best_split = -1
        for i in range(mid, 10, -1):
            if raw[i] == " ":
                best_split = i
                break
        if best_split == -1:
            for i in range(mid, len(raw) - 5):
                if raw[i] == " ":
                    best_split = i
                    break
        formatted = (
            raw[:best_split] + "\n" + raw[best_split + 1 :] if best_split != -1 else raw
        )
    return {"start": round(start_s, 3), "end": round(end_s, 3), "text": formatted}


def build_subtitle_chunks(aligned_tokens: list[dict], time_offset: float) -> list[dict]:
    """Max 2 lines, ~42 chars per line, full punctuation, natural phrase breaks."""
    chunks = []
    cur_words: list[dict] = []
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


async def synth_beat(
    text: str, out_mp3: Path, voice: str, rate: str, pitch: str
) -> list[dict]:
    import edge_tts  # type: ignore

    comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
    word_events: list[dict] = []
    with out_mp3.open("wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                word_events.append(
                    {
                        "text": chunk["text"],
                        "offset": chunk["offset"],
                        "duration": chunk["duration"],
                    }
                )
    return word_events


def make_silence_mp3(ffmpeg_exe: str, duration_sec: float, out_path: Path) -> None:
    subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            "-f",
            "lavfi",
            "-i",
            "anullsrc=r=24000:cl=mono",
            "-t",
            f"{duration_sec:.3f}",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "128k",
            str(out_path),
        ],
        capture_output=True,
        check=True,
    )


def generate_narration(
    project_dir: Path,
    allow_short: bool = False,
    include_outro: bool = True,
) -> dict:
    script_path = project_dir / "script_beats.json"
    narration_dir = project_dir / "assets" / "narration"
    output_dir = project_dir / "output"
    timeline_path = project_dir / "timeline.json"

    narration_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    data = json.loads(script_path.read_text(encoding="utf-8"))
    lang = data.get("language", "en")
    preset = VOICE_PRESETS.get(lang, VOICE_PRESETS["en"])
    voice = data.get("voice", preset["voice"])
    rate = data.get("rate", preset["rate"])
    pitch = data.get("pitch", preset["pitch"])

    ffmpeg_exe = get_ffmpeg_exe()
    beats_out = []
    subtitles_out = []
    concat_entries = []
    chapters: list[tuple[float, str]] = []
    seen_sections: set[str] = set()

    # Start narration within 0.25s (production rule: <= 0.5s, no black opening)
    lead_in = 0.25
    lead_sil = narration_dir / "_lead_silence.mp3"
    make_silence_mp3(ffmpeg_exe, lead_in, lead_sil)
    concat_entries.append(lead_sil)
    cursor = lead_in

    for idx, beat in enumerate(data["beats"]):
        beat_id = beat["id"]
        text = beat["text"].strip()
        beat_mp3 = narration_dir / f"{idx:03d}_{beat_id}.mp3"
        print(f"Synthesizing [{idx + 1}/{len(data['beats'])}] {beat_id} ({voice})...")
        word_events = asyncio.run(synth_beat(text, beat_mp3, voice, rate, pitch))
        dur = get_audio_duration(ffmpeg_exe, beat_mp3)

        aligned = align_punctuation(text, word_events)
        sentences = split_sentences(aligned, cursor)
        sub_chunks = build_subtitle_chunks(aligned, cursor)
        subtitles_out.extend(sub_chunks)

        section = beat.get("section", "")
        if section and section not in seen_sections:
            seen_sections.add(section)
            first_ts = 0.0 if not chapters else cursor
            chapters.append((first_ts, section))

        pause_after = float(beat.get("pauseAfter", 0.9))
        beats_out.append(
            {
                "id": beat_id,
                "section": section,
                "caption": beat.get("caption", ""),
                "swell": bool(beat.get("swell", False)),
                "startTime": round(cursor, 3),
                "endTime": round(cursor + dur, 3),
                "duration": round(dur, 3),
                "pauseAfter": pause_after,
                "sentences": sentences,
            }
        )

        concat_entries.append(beat_mp3)
        cursor += dur

        if pause_after > 0:
            pause_mp3 = narration_dir / f"_pause_{idx:03d}.mp3"
            make_silence_mp3(ffmpeg_exe, pause_after, pause_mp3)
            concat_entries.append(pause_mp3)
            cursor += pause_after

    # Reserve 20 seconds calm outro for YouTube end screen
    if include_outro:
        outro_mp3 = narration_dir / "_outro_silence.mp3"
        make_silence_mp3(ffmpeg_exe, OUTRO_DURATION_SEC, outro_mp3)
        concat_entries.append(outro_mp3)
        cursor += OUTRO_DURATION_SEC

    concat_list = narration_dir / "concat_list.txt"
    concat_list.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in concat_entries),
        encoding="utf-8",
    )
    full_narration = narration_dir / "narration_full.mp3"
    subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            "-ar",
            "44100",
            str(full_narration),
        ],
        capture_output=True,
        check=True,
    )

    total_duration = round(get_audio_duration(ffmpeg_exe, full_narration), 3)
    timeline = {
        "title": data["title"],
        "channel": data.get("channel", "History Unfolded"),
        "language": lang,
        "grade": data.get("grade", "archival_warm"),
        "totalDuration": total_duration,
        "beats": beats_out,
        "subtitles": subtitles_out,
    }
    timeline_path.write_text(json.dumps(timeline, indent=2), encoding="utf-8")

    # Export SRT
    srt_lines = []
    for i, sub in enumerate(subtitles_out, start=1):
        srt_lines.append(str(i))
        srt_lines.append(
            f"{format_srt_time(sub['start'])} --> {format_srt_time(sub['end'])}"
        )
        srt_lines.append(sub["text"])
        srt_lines.append("")
    (output_dir / "subtitles.srt").write_text("\n".join(srt_lines), encoding="utf-8")

    # Export chapters.txt
    chapter_lines = [f"{format_chapter_time(ts)} {name}" for ts, name in chapters]
    (output_dir / "chapters.txt").write_text("\n".join(chapter_lines), encoding="utf-8")

    print(
        f"Narration complete: {total_duration:.1f}s ({total_duration / 60:.2f} min), "
        f"{len(beats_out)} beats, {len(subtitles_out)} subtitle cues."
    )

    if not allow_short and total_duration < MIN_DURATION_SEC:
        raise ValueError(
            f"Video duration {total_duration:.1f}s ({total_duration/60:.2f} min) is BELOW "
            f"the History Unfolded minimum of {MIN_DURATION_SEC/60:.0f} minutes ({MIN_DURATION_SEC:.0f}s). "
            f"Expand script_beats.json (~1,200-3,400 words for 8-25 min)."
        )
    if total_duration > MAX_DURATION_SEC:
        raise ValueError(
            f"Video duration {total_duration:.1f}s ({total_duration/60:.2f} min) EXCEEDS "
            f"the History Unfolded maximum of {MAX_DURATION_SEC/60:.0f} minutes ({MAX_DURATION_SEC:.0f}s). "
            f"Trim script_beats.json to stay within 8-25 minutes."
        )

    return timeline

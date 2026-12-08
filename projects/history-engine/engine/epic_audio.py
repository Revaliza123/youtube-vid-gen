"""Audio for an EpicDoc episode: narration placed line by line, music cues ducked under it,
mastered to -14 LUFS / -1 dBTP.

Reads build/narration_plan.json and build/music_plan.json written by build_epic.py.
Narration chunks and music are downloaded once into assets/ (URLs from the plans and
assets/remote_assets.json).
"""

from __future__ import annotations

import json
import re
import subprocess
import urllib.request
from pathlib import Path

from .config import HTTP_HEADERS, MAX_TRUE_PEAK_DBTP, TARGET_LUFS, get_ffmpeg_exe

MUSIC_GAIN_DB = -17.0        # music bed under narration (before ducking)
MUSIC_ALONE_GAIN_DB = -9.0   # music level when there is no narration at all (review mixes)
FADE_S = 1.6


def _download(url: str, dst: Path) -> Path:
    if dst.exists() and dst.stat().st_size > 0:
        return dst
    dst.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers=HTTP_HEADERS)
    with urllib.request.urlopen(req, timeout=120) as r, open(dst, "wb") as f:
        f.write(r.read())
    print(f"[audio] downloaded {dst.name}")
    return dst


def _duration(path: Path) -> float:
    """Length in seconds, read from ffmpeg's own banner (ffprobe is not always installed)."""
    out = subprocess.run([get_ffmpeg_exe(), "-hide_banner", "-i", str(path)], capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", out.stderr)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0


def fetch_audio(episode_dir: Path, narration: bool = True) -> None:
    build = episode_dir / "build"
    remote = json.loads((episode_dir / "assets" / "remote_assets.json").read_text())
    for cue, url in remote.get("music", {}).items():
        _download(url, episode_dir / "assets" / "music" / f"{cue}.mp3")
    if narration:
        plan = json.loads((build / "narration_plan.json").read_text())
        for i, url in enumerate(plan["chunks"]):
            _download(url, episode_dir / "assets" / "narration" / f"chunk{i}.mp3")


def mix(episode_dir: Path, total_s: float, narration: bool = True, out: Path | None = None) -> Path:
    """Writes build/mix.wav (48 kHz stereo)."""
    ffmpeg = get_ffmpeg_exe()
    build = episode_dir / "build"
    out = out or build / "mix.wav"
    music = json.loads((build / "music_plan.json").read_text())
    inputs: list[str] = []
    filters: list[str] = []
    labels_music: list[str] = []

    for i, cue in enumerate(music):
        f = episode_dir / "assets" / cue["file"]
        if not f.exists():
            print(f"[audio] missing {f.name}, skipped")
            continue
        start, end = float(cue["start"]), float(cue["end"])
        # let each cue ring a little past the next one's entry so changes cross-fade
        length = (end - start) + (FADE_S if i + 1 < len(music) else 0)
        src_len = _duration(f) or length
        idx = len(inputs) // 2
        inputs += ["-i", str(f)]
        loop = "aloop=loop=-1:size=2147483647," if src_len < length - 0.5 else ""
        gain = MUSIC_GAIN_DB if narration else MUSIC_ALONE_GAIN_DB
        lab = f"m{idx}"
        filters.append(
            f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,{loop}atrim=0:{length:.3f},asetpts=N/SR/TB,"
            f"afade=t=in:d={min(FADE_S, length / 3):.2f},afade=t=out:st={max(0, length - FADE_S):.3f}:d={FADE_S},"
            f"volume={gain}dB,adelay={int(start * 1000)}:all=1[{lab}]"
        )
        labels_music.append(f"[{lab}]")

    labels_voice: list[str] = []
    if narration:
        plan = json.loads((build / "narration_plan.json").read_text())
        chunk_idx: dict[int, int] = {}
        for ci in range(len(plan["chunks"])):
            f = episode_dir / "assets" / "narration" / f"chunk{ci}.mp3"
            if not f.exists():
                raise FileNotFoundError(f"{f} missing: run the fetch step first")
            chunk_idx[ci] = len(inputs) // 2
            inputs += ["-i", str(f)]
        # split each chunk once, then cut its lines out
        per_chunk: dict[int, list[dict]] = {}
        for ln in plan["lines"]:
            per_chunk.setdefault(ln["chunk"], []).append(ln)
        for ci, lines in per_chunk.items():
            outs = "".join(f"[c{ci}_{j}]" for j in range(len(lines)))
            filters.append(f"[{chunk_idx[ci]}:a]aresample=48000,aformat=channel_layouts=stereo,asplit={len(lines)}{outs}")
            for j, ln in enumerate(lines):
                lab = f"v{ci}_{j}"
                filters.append(
                    f"[c{ci}_{j}]atrim={ln['src']:.4f}:{ln['src'] + ln['d']:.4f},asetpts=N/SR/TB,"
                    f"afade=t=in:d=0.02,afade=t=out:st={max(0, ln['d'] - 0.04):.4f}:d=0.04,adelay={int(round(ln['at'] * 1000))}:all=1[{lab}]"
                )
                labels_voice.append(f"[{lab}]")

    if not labels_music and not labels_voice:
        raise RuntimeError("nothing to mix")
    if labels_music:
        filters.append(f"{''.join(labels_music)}amix=inputs={len(labels_music)}:normalize=0:duration=longest[mus]")
    if labels_voice:
        filters.append(f"{''.join(labels_voice)}amix=inputs={len(labels_voice)}:normalize=0:duration=longest,volume=0dB[vo]")
    if labels_music and labels_voice:
        filters.append("[vo]asplit=2[vo1][vo2]")
        filters.append("[mus][vo2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=450[duck]")
        filters.append("[duck][vo1]amix=inputs=2:normalize=0:duration=longest[pre]")
    else:
        filters.append(f"{'[mus]' if labels_music else '[vo]'}anull[pre]")
    filters.append(
        f"[pre]apad=whole_dur={total_s:.3f},atrim=0:{total_s:.3f},"
        f"loudnorm=I={TARGET_LUFS}:TP={MAX_TRUE_PEAK_DBTP}:LRA=11,aresample=48000[out]"
    )
    script = build / "mix_filter.txt"
    script.write_text(";\n".join(filters))
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", *inputs, "-filter_complex_script", str(script),
           "-map", "[out]", "-ac", "2", "-ar", "48000", str(out)]
    subprocess.run(cmd, check=True)
    print(f"[audio] mix -> {out} ({_duration(out):.1f}s)")
    return out


def mux(video: Path, audio: Path, out: Path, srt: Path | None = None, duration: float | None = None) -> Path:
    # -shortest also counts the subtitle track, which ends at the last caption and would cut the
    # outro; with a known length, trim to it instead.
    ffmpeg = get_ffmpeg_exe()
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(video), "-i", str(audio)]
    if srt and srt.exists():
        cmd += ["-i", str(srt), "-map", "0:v", "-map", "1:a", "-map", "2:s", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a"]
    cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "256k"]
    cmd += ["-t", f"{duration:.3f}"] if duration else ["-shortest"]
    cmd += ["-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    return out

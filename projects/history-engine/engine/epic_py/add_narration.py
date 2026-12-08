"""Put the narration onto an already rendered EpicDoc MP4 without rendering the picture again.

Standalone: needs only Python 3 and ffmpeg. Run it next to its kit folder:

    python add_narration.py <video.mp4> [--kit narration-kit] [--out video-narrated.mp4]

The kit holds narration_plan.json, music_plan.json, music/*.mp3 and subtitles.srt. The
narration chunks are downloaded from the URLs in narration_plan.json into kit/narration/.
The picture is copied as is; the audio is remixed (music ducked under the voice, -14 LUFS).
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import urllib.request
from pathlib import Path

MUSIC_GAIN_DB = -17.0
FADE_S = 1.6
TARGET_LUFS = -14.0
TP = -1.0


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if not exe:
        try:
            import imageio_ffmpeg  # type: ignore
            exe = imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:
            raise SystemExit("ffmpeg not found: install it or `pip install imageio-ffmpeg`")
    return exe


def duration(path: Path) -> float:
    out = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(path)], capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", out.stderr)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0


def download(url: str, dst: Path) -> None:
    if dst.exists() and dst.stat().st_size > 0:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dst, "wb") as f:
        f.write(r.read())
    print("downloaded", dst.name)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--kit", default=None)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    video = Path(a.video).resolve()
    kit = Path(a.kit).resolve() if a.kit else Path(__file__).resolve().parent
    out = Path(a.out) if a.out else video.with_name(video.stem + "-narrated.mp4")
    plan = json.loads((kit / "narration_plan.json").read_text(encoding="utf-8"))
    music = json.loads((kit / "music_plan.json").read_text(encoding="utf-8"))
    total = duration(video)

    for i, url in enumerate(plan["chunks"]):
        download(url, kit / "narration" / f"chunk{i}.mp3")

    inputs: list[str] = []
    filters: list[str] = []
    lm: list[str] = []
    for i, cue in enumerate(music):
        f = kit / cue["file"]
        if not f.exists():
            print("missing", f.name, "(skipped)")
            continue
        start, end = float(cue["start"]), float(cue["end"])
        length = (end - start) + (FADE_S if i + 1 < len(music) else 0)
        src_len = duration(f) or length
        idx = len(inputs) // 2
        inputs += ["-i", str(f)]
        loop = "aloop=loop=-1:size=2147483647," if src_len < length - 0.5 else ""
        filters.append(
            f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,{loop}atrim=0:{length:.3f},asetpts=N/SR/TB,"
            f"afade=t=in:d={min(FADE_S, length / 3):.2f},afade=t=out:st={max(0, length - FADE_S):.3f}:d={FADE_S},"
            f"volume={MUSIC_GAIN_DB}dB,adelay={int(start * 1000)}:all=1[m{idx}]")
        lm.append(f"[m{idx}]")
    cidx = {}
    for ci in range(len(plan["chunks"])):
        cidx[ci] = len(inputs) // 2
        inputs += ["-i", str(kit / "narration" / f"chunk{ci}.mp3")]
    per: dict[int, list] = {}
    for ln in plan["lines"]:
        per.setdefault(ln["chunk"], []).append(ln)
    lv: list[str] = []
    for ci, lines in per.items():
        outs = "".join(f"[c{ci}_{j}]" for j in range(len(lines)))
        filters.append(f"[{cidx[ci]}:a]aresample=48000,aformat=channel_layouts=stereo,asplit={len(lines)}{outs}")
        for j, ln in enumerate(lines):
            filters.append(
                f"[c{ci}_{j}]atrim={ln['src']:.4f}:{ln['src'] + ln['d']:.4f},asetpts=N/SR/TB,"
                f"afade=t=in:d=0.02,afade=t=out:st={max(0, ln['d'] - 0.04):.4f}:d=0.04,"
                f"adelay={int(round(ln['at'] * 1000))}:all=1[v{ci}_{j}]")
            lv.append(f"[v{ci}_{j}]")
    filters.append(f"{''.join(lv)}amix=inputs={len(lv)}:normalize=0:duration=longest[vo]")
    if lm:
        filters.append(f"{''.join(lm)}amix=inputs={len(lm)}:normalize=0:duration=longest[mus]")
        filters.append("[vo]asplit=2[vo1][vo2]")
        filters.append("[mus][vo2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=450[duck]")
        filters.append("[duck][vo1]amix=inputs=2:normalize=0:duration=longest[pre]")
    else:
        filters.append("[vo]anull[pre]")
    filters.append(f"[pre]apad=whole_dur={total:.3f},atrim=0:{total:.3f},"
                   f"loudnorm=I={TARGET_LUFS}:TP={TP}:LRA=11,aresample=48000[out]")
    script = kit / "mix_filter.txt"
    script.write_text(";\n".join(filters), encoding="utf-8")
    mixf = kit / "mix.wav"
    tail = ["-map", "[out]", "-ac", "2", "-ar", "48000", str(mixf)]
    base = [ffmpeg(), "-y", "-hide_banner", "-loglevel", "error", *inputs]
    # ffmpeg 7+ reads a filter graph from a file with "-/filter_complex"; older builds only know
    # "-filter_complex_script" (removed in newer releases). Try the new form first, then the old one.
    for opt in ("-/filter_complex", "-filter_complex_script"):
        r = subprocess.run([*base, opt, str(script), *tail])
        if r.returncode == 0:
            break
    else:
        raise SystemExit("ffmpeg could not mix the narration; see the error above")
    cmd = [ffmpeg(), "-y", "-hide_banner", "-loglevel", "error", "-i", str(video), "-i", str(mixf)]
    srt = kit / "subtitles.srt"
    if srt.exists():
        cmd += ["-i", str(srt), "-map", "0:v", "-map", "1:a", "-map", "2:s", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a"]
    cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    print("done:", out)


if __name__ == "__main__":
    main()

"""Automated Quality Check for History Unfolded documentaries (8-25 min, visual mix, LUFS, black frames, contact sheets)."""

from __future__ import annotations

import json
import math
import re
import subprocess
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from .config import (
    MAX_DURATION_SEC,
    MAX_IMAGE_RATIO,
    MAX_TRUE_PEAK_DBTP,
    MIN_DURATION_SEC,
    MIN_VIDEO_RATIO,
    TARGET_LUFS,
    get_ffmpeg_exe,
)


def parse_ts(ts_str: str) -> float:
    m, s = ts_str.split(":")
    return int(m) * 60 + int(s)


def parse_ffmpeg_duration(dur_str: str) -> float:
    h, m, s = dur_str.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def make_grid(images_with_labels: list[tuple[Path, str]], out_path: Path, cols: int = 4) -> None:
    if not images_with_labels:
        return
    tw, th = 480, 270
    rows = math.ceil(len(images_with_labels) / cols)
    canvas = Image.new("RGB", (cols * tw, rows * th), (18, 14, 10))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()

    for idx, (img_p, label) in enumerate(images_with_labels):
        r, c = divmod(idx, cols)
        x, y = c * tw, r * th
        if img_p.exists():
            with Image.open(img_p) as im:
                thumb = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
                canvas.paste(thumb, (x, y))
        draw.rectangle([x, y, x + tw, y + 22], fill=(12, 8, 4))
        draw.text((x + 8, y + 5), label[:58], fill=(238, 196, 104), font=font)

    canvas.save(out_path)


def run_quality_check(
    project_dir: Path,
    video_name: str | None = None,
    allow_short: bool = False,
) -> dict[str, Any]:
    output_dir = project_dir / "output"
    video_path = output_dir / (video_name or f"{project_dir.name}.mp4")
    timeline = json.loads((project_dir / "timeline.json").read_text(encoding="utf-8"))
    shots = json.loads((project_dir / "shot_list.json").read_text(encoding="utf-8"))

    ffmpeg_exe = get_ffmpeg_exe()
    tmp_dir = output_dir / "_qc_frames"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    # 1. Stream & duration info
    info = subprocess.run([ffmpeg_exe, "-i", str(video_path)], capture_output=True, text=True)
    dur_m = re.search(r"Duration:\s*(\d+:\d+:\d+\.\d+)", info.stderr)
    res_m = re.search(r"(\d{3,4}x\d{3,4})", info.stderr)
    dur_str = dur_m.group(1) if dur_m else "00:00:00.00"
    dur_sec = parse_ffmpeg_duration(dur_str) if dur_m else 0.0
    resolution = res_m.group(1) if res_m else "unknown"

    # 2. Loudness check
    ln = subprocess.run(
        [
            ffmpeg_exe,
            "-i",
            str(video_path),
            "-af",
            f"loudnorm=I={TARGET_LUFS}:TP={MAX_TRUE_PEAK_DBTP}:LRA=11:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
    )
    jm = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", ln.stderr, re.DOTALL)
    loudness = json.loads(jm.group(0)) if jm else {}

    # 3. Black frame check
    blk = subprocess.run(
        [
            ffmpeg_exe,
            "-i",
            str(video_path),
            "-vf",
            "blackdetect=d=0.15:pix_th=0.05",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
    )
    black_events = [l.strip() for l in blk.stderr.splitlines() if "black_start:" in l]

    # 4. Visual mix audit
    dur_by_type = {"video": 0.0, "3d": 0.0, "image": 0.0}
    for sh in shots:
        mt = sh.get("mediaType", "image")
        dur_by_type[mt] = dur_by_type.get(mt, 0.0) + max(0.0, sh["end"] - sh["start"])
    tot_sh = max(sum(dur_by_type.values()), 0.001)
    vid_ratio = round(dur_by_type["video"] / tot_sh, 3)
    td_ratio = round(dur_by_type["3d"] / tot_sh, 3)
    img_ratio = round(dur_by_type["image"] / tot_sh, 3)

    # 5. Chapter frames contact sheet
    chapters_path = output_dir / "chapters.txt"
    ch_imgs = []
    if chapters_path.exists():
        for idx, line in enumerate(chapters_path.read_text(encoding="utf-8").splitlines()):
            if not line.strip():
                continue
            ts_str, name = line.split(" ", 1)
            sec = min(parse_ts(ts_str) + 0.5, max(0.0, dur_sec - 0.5))
            out_f = tmp_dir / f"ch_{idx:02d}.jpg"
            subprocess.run(
                [ffmpeg_exe, "-y", "-ss", str(sec), "-i", str(video_path), "-frames:v", "1", str(out_f)],
                capture_output=True,
            )
            ch_imgs.append((out_f, f"{ts_str} {name}"))
        make_grid(ch_imgs, output_dir / "contact_sheet_chapters.png", cols=4)

    # 6. Every 20s frames contact sheet
    s20_imgs = []
    step = 20 if dur_sec >= 40 else max(2, int(dur_sec // 4) or 1)
    for sec in range(0, max(1, int(dur_sec)), step):
        out_f = tmp_dir / f"t_{sec:04d}.jpg"
        subprocess.run(
            [ffmpeg_exe, "-y", "-ss", str(sec), "-i", str(video_path), "-frames:v", "1", str(out_f)],
            capture_output=True,
        )
        s20_imgs.append((out_f, f"{sec // 60}:{sec % 60:02d}"))
    make_grid(s20_imgs, output_dir / "contact_sheet_20s.png", cols=5)

    # Evaluate pass/fail gates
    failures: list[str] = []
    if not allow_short and dur_sec < MIN_DURATION_SEC:
        failures.append(f"Duration {dur_sec:.1f}s < minimum {MIN_DURATION_SEC:.0f}s (8 min)")
    if dur_sec > MAX_DURATION_SEC:
        failures.append(f"Duration {dur_sec:.1f}s > maximum {MAX_DURATION_SEC:.0f}s (25 min)")
    if resolution != "1920x1080":
        failures.append(f"Resolution {resolution} != 1920x1080")
    if len(black_events) > 0:
        failures.append(f"{len(black_events)} black frame interval(s) detected")
    if vid_ratio < MIN_VIDEO_RATIO:
        failures.append(
            f"Video footage ratio {vid_ratio*100:.1f}% < required {MIN_VIDEO_RATIO*100:.0f}%"
        )
    if img_ratio > MAX_IMAGE_RATIO:
        failures.append(
            f"Still-image ratio {img_ratio*100:.1f}% > maximum {MAX_IMAGE_RATIO*100:.0f}%"
        )
    try:
        lufs_val = float(loudness.get("input_i", -99))
        tp_val = float(loudness.get("input_tp", 0))
        if abs(lufs_val - TARGET_LUFS) > 1.8:
            failures.append(f"Integrated loudness {lufs_val} LUFS outside -14 +/- 1.8 LUFS")
        if tp_val > MAX_TRUE_PEAK_DBTP + 0.2:
            failures.append(f"True peak {tp_val} dBTP exceeds -1.0 dBTP")
    except ValueError:
        pass

    report = {
        "passed": len(failures) == 0,
        "failures": failures,
        "duration": dur_str,
        "duration_sec": round(dur_sec, 2),
        "resolution": resolution,
        "visual_mix": {
            "video_pct": round(vid_ratio * 100, 1),
            "three_d_pct": round(td_ratio * 100, 1),
            "image_pct": round(img_ratio * 100, 1),
        },
        "integrated_lufs": loudness.get("input_i"),
        "true_peak_dbtp": loudness.get("input_tp"),
        "black_frames_detected": len(black_events),
        "black_events": black_events,
        "chapters_checked": len(ch_imgs),
        "frames_checked": len(s20_imgs),
    }
    (output_dir / "quality_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return report

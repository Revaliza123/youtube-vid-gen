import csv
import json
import math
import re
import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
VIDEO_PATH = OUTPUT_DIR / "the_hittites_erased_from_history.mp4"
TIMELINE_PATH = BASE_DIR / "timeline.json"


def parse_ts(ts_str: str) -> float:
    m, s = ts_str.split(":")
    return int(m) * 60 + int(s)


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


def main():
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    tmp_dir = OUTPUT_DIR / "_qc_frames"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    # 1. Stream & duration info
    info = subprocess.run([ffmpeg_exe, "-i", str(VIDEO_PATH)], capture_output=True, text=True)
    dur_m = re.search(r"Duration:\s*(\d+:\d+:\d+\.\d+)", info.stderr)
    res_m = re.search(r"(\d{3,4}x\d{3,4})", info.stderr)

    # 2. Loudness check on final MP4
    ln = subprocess.run(
        [ffmpeg_exe, "-i", str(VIDEO_PATH), "-af", "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    jm = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", ln.stderr, re.DOTALL)
    loudness = json.loads(jm.group(0)) if jm else {}

    # 3. Black frame check
    blk = subprocess.run(
        [ffmpeg_exe, "-i", str(VIDEO_PATH), "-vf", "blackdetect=d=0.1:pix_th=0.05", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    black_events = [l.strip() for l in blk.stderr.splitlines() if "black_start:" in l]

    # 4. Chapter frames
    chapters = (OUTPUT_DIR / "chapters.txt").read_text(encoding="utf-8").splitlines()
    ch_imgs = []
    for idx, line in enumerate(chapters):
        if not line.strip():
            continue
        ts_str, name = line.split(" ", 1)
        sec = parse_ts(ts_str) + 0.5
        out_f = tmp_dir / f"ch_{idx:02d}.jpg"
        subprocess.run([ffmpeg_exe, "-y", "-ss", str(sec), "-i", str(VIDEO_PATH), "-frames:v", "1", str(out_f)], capture_output=True)
        ch_imgs.append((out_f, f"{ts_str} {name}"))
    make_grid(ch_imgs, OUTPUT_DIR / "contact_sheet_chapters.png", cols=4)

    # 5. Every 20s frames
    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    total_dur = float(timeline["totalDuration"])
    s20_imgs = []
    for sec in range(0, int(total_dur), 20):
        out_f = tmp_dir / f"t_{sec:04d}.jpg"
        subprocess.run([ffmpeg_exe, "-y", "-ss", str(sec), "-i", str(VIDEO_PATH), "-frames:v", "1", str(out_f)], capture_output=True)
        s20_imgs.append((out_f, f"{sec // 60}:{sec % 60:02d}"))
    make_grid(s20_imgs, OUTPUT_DIR / "contact_sheet_20s.png", cols=5)

    report = {
        "duration": dur_m.group(1) if dur_m else "unknown",
        "resolution": res_m.group(1) if res_m else "unknown",
        "integrated_lufs": loudness.get("input_i"),
        "true_peak_dbtp": loudness.get("input_tp"),
        "black_frames_detected": len(black_events),
        "black_events": black_events,
        "chapters_checked": len(ch_imgs),
        "frames_20s_checked": len(s20_imgs),
    }
    (OUTPUT_DIR / "quality_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

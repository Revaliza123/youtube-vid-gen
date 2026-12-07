"""Sync project assets into the shared Remotion engine and render 1080p MP4 (with resumable chunking for 8-25 min videos)."""

from __future__ import annotations

import json
import math
import shutil
import subprocess
from pathlib import Path
from PIL import Image

from .config import REMOTION_DIR, get_ffmpeg_exe


def sync_assets_to_remotion(project_dir: Path) -> None:
    public_assets = REMOTION_DIR / "public" / "assets"
    src_data = REMOTION_DIR / "src" / "data"

    if public_assets.exists():
        shutil.rmtree(public_assets)
    (public_assets / "videos").mkdir(parents=True, exist_ok=True)
    (public_assets / "images").mkdir(parents=True, exist_ok=True)
    (public_assets / "audio").mkdir(parents=True, exist_ok=True)
    src_data.mkdir(parents=True, exist_ok=True)

    videos_dir = project_dir / "assets" / "videos"
    if videos_dir.exists():
        for vid in videos_dir.glob("*.mp4"):
            shutil.copy2(vid, public_assets / "videos" / vid.name)

    Image.MAX_IMAGE_PIXELS = None
    images_dir = project_dir / "assets" / "images"
    if images_dir.exists():
        for img_path in images_dir.glob("*"):
            if img_path.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
                continue
            dest = public_assets / "images" / img_path.name
            with Image.open(img_path) as im:
                w, h = im.size
                if w > 2400:
                    new_h = int(h * (2400 / w))
                    im.convert("RGB").resize((2400, new_h), Image.Resampling.LANCZOS).save(
                        dest, quality=92
                    )
                else:
                    shutil.copy2(img_path, dest)

    shutil.copy2(
        project_dir / "assets" / "audio" / "final_mix.mp3",
        public_assets / "audio" / "final_mix.mp3",
    )
    shutil.copy2(project_dir / "timeline.json", src_data / "timeline.json")
    shutil.copy2(project_dir / "shot_list.json", src_data / "shot_list.json")
    print(f"Synced project assets from {project_dir.name} to shared Remotion engine.")


def _remotion_runner() -> list[str]:
    local_bin = REMOTION_DIR / "node_modules" / ".bin" / (
        "remotion.cmd" if shutil.which("cmd") else "remotion"
    )
    if local_bin.exists():
        return [str(local_bin)]
    bunx_exe = shutil.which("bunx") or shutil.which("npx") or "npx"
    return [bunx_exe, "remotion"]


def render_project(
    project_dir: Path,
    output_name: str | None = None,
    frames: str | None = None,
    concurrency: int = 2,
    chunk_frames: int = 3600,
) -> Path:
    """Render 1080p MP4. For long-form videos (> chunk_frames), renders in resumable 2-minute chunks."""
    sync_assets_to_remotion(project_dir)
    output_dir = project_dir / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    out_file = output_dir / (output_name or f"{project_dir.name}.mp4")

    timeline = json.loads((project_dir / "timeline.json").read_text(encoding="utf-8"))
    fps = 30
    total_frames = max(1, math.ceil(float(timeline.get("totalDuration", 10)) * fps))
    runner = _remotion_runner()

    # Single-pass render for explicit --frames or short clips
    if frames or total_frames <= chunk_frames:
        cmd = [
            *runner,
            "render",
            "src/index.ts",
            "HistoryUnfoldedDoc",
            str(out_file.resolve()),
            "--codec=h264",
            "--crf=20",
            "--gl=angle",
            f"--concurrency={concurrency}",
            "--overwrite",
        ]
        if frames:
            cmd.append(f"--frames={frames}")
        print(f"Rendering video -> {out_file} ...")
        subprocess.run(cmd, cwd=str(REMOTION_DIR), check=True)
        print(f"Render finished: {out_file}")
        return out_file

    # Resumable chunked rendering for 8-25 min long-form documentaries
    chunks_dir = output_dir / "_render_chunks"
    chunks_dir.mkdir(parents=True, exist_ok=True)
    n_chunks = math.ceil(total_frames / chunk_frames)
    chunk_files: list[Path] = []

    for idx in range(n_chunks):
        f0 = idx * chunk_frames
        f1 = min(total_frames - 1, (idx + 1) * chunk_frames - 1)
        chunk_mp4 = chunks_dir / f"chunk_{idx:03d}_{f0}_{f1}.mp4"
        chunk_files.append(chunk_mp4)

        if chunk_mp4.exists() and chunk_mp4.stat().st_size > 100_000:
            print(f"[RESUME] Skipping already-rendered chunk {idx + 1}/{n_chunks}: {chunk_mp4.name}")
            continue

        print(f"Rendering chunk {idx + 1}/{n_chunks} (frames {f0}-{f1} of {total_frames})...")
        cmd = [
            *runner,
            "render",
            "src/index.ts",
            "HistoryUnfoldedDoc",
            str(chunk_mp4.resolve()),
            "--codec=h264",
            "--crf=20",
            "--gl=angle",
            "--muted",
            f"--frames={f0}-{f1}",
            f"--concurrency={concurrency}",
            "--overwrite",
        ]
        subprocess.run(cmd, cwd=str(REMOTION_DIR), check=True)

    # Concatenate video chunks seamlessly and mux mastered audio track (-14 LUFS)
    ffmpeg_exe = get_ffmpeg_exe()
    concat_txt = chunks_dir / "concat.txt"
    concat_txt.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in chunk_files),
        encoding="utf-8",
    )
    audio_mp3 = project_dir / "assets" / "audio" / "final_mix.mp3"
    print(f"Concatenating {n_chunks} chunks + muxing mastered audio -> {out_file} ...")
    subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_txt),
            "-i",
            str(audio_mp3),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(out_file.resolve()),
        ],
        capture_output=True,
        check=True,
    )
    print(f"Render finished: {out_file}")
    return out_file

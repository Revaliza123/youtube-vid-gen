"""Render an EpicDoc episode end to end: timeline -> silent video (Remotion) -> audio mix -> MP4.

  python -m engine.cli epic-render --project ../bronze-age-writing-doc            # full 1080p
  python -m engine.cli epic-render --project ../bronze-age-writing-doc --scale 0.5 --frames 0-900   # quick check
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from .build_epic import build_epic
from .config import REMOTION_DIR, get_ffmpeg_exe
from .epic_audio import fetch_audio, mix, mux


def _npx() -> str:
    exe = shutil.which("npx") or shutil.which("npx.cmd")
    if not exe:
        raise RuntimeError("npx not found: install Node.js 18+ and run `npm install` (or `bun install`) in remotion/")
    return exe


def render_epic(project_dir: Path, scale: float = 1.0, frames: str | None = None, concurrency: int | None = None,
                narration: bool = True, subtitles_burned: bool = False, crf: int = 18) -> Path:
    episode = project_dir / "epic"
    slug = project_dir.name.removesuffix("-doc")
    if not (REMOTION_DIR / "public" / "epic" / "parchment.jpg").exists():
        from . import epic_textures  # textures are git-ignored; they are generated, seeded and identical every time
        epic_textures.main()
    paintings = episode / "assets" / "paintings"
    if not paintings.exists() or not any(paintings.iterdir()):
        raise RuntimeError(f"paintings missing: unzip the episode's paintings into {paintings}")
    build_epic(episode, slug, show_subtitles=subtitles_burned)
    build = episode / "build"
    timeline = json.loads((build / "timeline.json").read_text())
    total_s = timeline["durationInFrames"] / timeline["fps"]

    silent = build / "video_silent.mp4"
    cmd = [_npx(), "remotion", "render", "src/index.ts", "EpicDoc", str(silent), f"--props={build / 'props.json'}",
           f"--scale={scale}", f"--crf={crf}", "--image-format=jpeg", "--jpeg-quality=92", "--log=info"]
    if frames:
        cmd.append(f"--frames={frames}")
    if concurrency:
        cmd.append(f"--concurrency={concurrency}")
    print("[epic] rendering video:", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=REMOTION_DIR)

    fetch_audio(episode, narration=narration)
    audio = mix(episode, total_s, narration=narration)
    if frames:
        a, _, b = frames.partition("-")
        start = int(a) / timeline["fps"]
        cut = build / "mix_part.wav"
        end = (int(b) + 1) / timeline["fps"] if b else total_s
        subprocess.run([get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", str(audio), "-ss", f"{start:.3f}", "-to", f"{end:.3f}", str(cut)], check=True)
        audio = cut
    out = project_dir / "output" / f"{slug}{'_preview' if scale < 1 or frames else ''}.mp4"
    out.parent.mkdir(exist_ok=True)
    mux(silent, audio, out, None if subtitles_burned or frames else build / "subtitles.srt")
    print(f"[epic] done -> {out}")
    return out

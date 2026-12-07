"""Core configuration, duration bounds, and visual-mix policy for History Unfolded."""

from __future__ import annotations

import shutil
from pathlib import Path

ENGINE_ROOT = Path(__file__).resolve().parent.parent
REMOTION_DIR = ENGINE_ROOT / "remotion"

# YouTube long-form documentary duration guardrails (8 to 25 minutes)
MIN_DURATION_SEC = 480.0   # 8:00
MAX_DURATION_SEC = 1500.0  # 25:00
OUTRO_DURATION_SEC = 20.0

# Visual mix policy: documentary video first, smooth 3D second, still images minority
MIN_VIDEO_RATIO = 0.55     # At least 55% real documentary/archival video (target 60-75%)
MAX_IMAGE_RATIO = 0.25     # At most 25% still images (target <= 15%)
MAX_IMAGE_SHOT_SEC = 8.0   # Still images must not stay static > 8s
MAX_VIDEO_SHOT_SEC = 12.0  # Calm documentary pacing for video/3D shots

# Audio loudness targets (YouTube documentary standard)
TARGET_LUFS = -14.0
MAX_TRUE_PEAK_DBTP = -1.0

VOICE_PRESETS = {
    "en": {"voice": "en-US-AndrewNeural", "rate": "-6%", "pitch": "-2Hz"},
    "id": {"voice": "id-ID-ArdiNeural", "rate": "-4%", "pitch": "-2Hz"},
}

HTTP_HEADERS = {
    "User-Agent": "HistoryUnfoldedEngine/2.0 (https://youtube.com; educational documentary)"
}


def get_ffmpeg_exe() -> str:
    """Resolve FFmpeg binary from imageio_ffmpeg or system PATH."""
    try:
        import imageio_ffmpeg  # type: ignore

        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        exe = shutil.which("ffmpeg")
        if exe:
            return exe
        raise RuntimeError(
            "FFmpeg not found. Install imageio-ffmpeg in your venv or add ffmpeg to PATH."
        )

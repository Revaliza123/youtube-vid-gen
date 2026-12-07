"""Generate cinematic documentary background score, duck under narration, and master to -14 LUFS."""

from __future__ import annotations

import json
import re
import subprocess
import wave
from pathlib import Path

import numpy as np

from .config import MAX_TRUE_PEAK_DBTP, TARGET_LUFS, get_ffmpeg_exe

SR = 44100


def lowpass(data: np.ndarray, cutoff: float, order: int = 2) -> np.ndarray:
    """Zero-phase Butterworth lowpass filter using pure NumPy FFT (no scipy required)."""
    n = len(data)
    if n < 4:
        return data.astype(np.float32)
    freqs = np.fft.rfftfreq(n, d=1.0 / SR)
    safe_cut = max(cutoff, 0.05)
    # Zero-phase (forward+backward) squared Butterworth response
    gain = 1.0 / (1.0 + (freqs / safe_cut) ** (2 * order))
    spectrum = np.fft.rfft(data.astype(np.float64)) * gain
    return np.fft.irfft(spectrum, n=n).astype(np.float32)


def write_stereo_wav(path: Path, sample_rate: int, stereo_float: np.ndarray) -> None:
    """Write a float32 [-1, 1] stereo array (N, 2) to a 16-bit PCM WAV using stdlib wave."""
    pcm = np.int16(np.clip(stereo_float, -1.0, 1.0) * 32767)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


def make_ambient_bed(n_samples: int, t: np.ndarray, mood: str) -> np.ndarray:
    """Create a rich, non-fatiguing orchestral drone suitable for 8-25 minute documentaries."""
    if mood == "maritime_epic":
        # Deep C-minor maritime strings (C2, G2, C3, Eb3)
        freqs = [65.41, 98.00, 130.81, 155.56]
        cutoff = 680.0
    elif mood == "archival_tension":
        # A-minor documentary strings (A1, E2, A2, C3)
        freqs = [55.00, 82.41, 110.00, 130.81]
        cutoff = 620.0
    else:
        # Ancient Mediterranean / D-Phrygian (D2, A2, D3)
        freqs = [73.42, 110.00, 146.83]
        cutoff = 740.0

    sig = np.zeros(n_samples, dtype=np.float32)
    for idx, f in enumerate(freqs):
        lfo = 0.65 + 0.35 * np.sin(2 * np.pi * (0.045 + idx * 0.013) * t + idx)
        s = (
            0.55 * np.sin(2 * np.pi * f * 0.9985 * t)
            + 0.55 * np.sin(2 * np.pi * f * 1.0015 * t)
            + 0.22 * np.sin(2 * np.pi * f * 2.0 * t)
            + 0.08 * np.sin(2 * np.pi * f * 3.0 * t)
        )
        sig += s * lfo * (0.26 if idx < 3 else 0.14)

    sig = lowpass(sig, cutoff, order=2).astype(np.float32)
    left = sig * 0.96 + 0.04 * np.roll(sig, 220)
    right = sig * 0.96 + 0.04 * np.roll(sig, -220)
    return np.stack([left, right], axis=1)


def add_subtle_pulse(mix: np.ndarray, start_s: float, end_s: float) -> None:
    """Soft documentary timpani/frame pulse during dramatic swell beats."""
    cursor = start_s + 0.5
    beat_idx = 0
    while cursor < end_s - 1.0:
        i0 = int(cursor * SR)
        dur = 0.5
        i1 = min(int((cursor + dur) * SR), len(mix))
        if i1 <= i0:
            break
        nt = np.arange(i1 - i0, dtype=np.float32) / SR
        f0 = 68.0 if beat_idx % 2 == 0 else 82.0
        amp = 0.065 if beat_idx % 2 == 0 else 0.038
        drum = np.sin(2 * np.pi * f0 * np.exp(-3.2 * nt) * nt) * np.exp(-6.8 * nt) * amp
        mix[i0:i1, 0] += drum
        mix[i0:i1, 1] += drum
        cursor += 1.35 if beat_idx % 2 == 0 else 0.85
        beat_idx += 1


def generate_music_and_mix(project_dir: Path, mood: str = "maritime_epic") -> dict:
    audio_dir = project_dir / "assets" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    timeline = json.loads((project_dir / "timeline.json").read_text(encoding="utf-8"))
    total_dur = float(timeline["totalDuration"])

    n_samples = int(round(total_dur * SR))
    t = np.arange(n_samples, dtype=np.float32) / SR
    mix = make_ambient_bed(n_samples, t, mood)

    # Dynamic volume envelope: duck ~20 dB under narration, swell gently during pauses and outro
    env = np.full(n_samples, 0.42, dtype=np.float32)
    for beat in timeline.get("beats", []):
        s0 = max(0, int(float(beat["startTime"]) * SR))
        s1 = min(n_samples, int(float(beat["endTime"]) * SR))
        if s1 > s0:
            env[s0:s1] = 0.11  # ~-19 dB ducking under voice
        if beat.get("swell"):
            add_subtle_pulse(mix, float(beat["startTime"]), float(beat["endTime"]))

    # Smooth envelope transitions
    env = lowpass(env, 1.2, order=2).astype(np.float32)
    env = np.clip(env, 0.09, 0.55)

    # Gentle 3s fade-out at the very end
    fade_n = min(int(3.0 * SR), n_samples)
    if fade_n > 0:
        env[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)

    mix *= env[:, None]
    peak = float(np.max(np.abs(mix))) + 1e-6
    mix = (mix / peak) * 0.45

    bgm_wav = audio_dir / "bgm.wav"
    write_stereo_wav(bgm_wav, SR, mix)

    ffmpeg_exe = get_ffmpeg_exe()
    narration_mp3 = project_dir / "assets" / "narration" / "narration_full.mp3"
    raw_mix = audio_dir / "raw_mix.wav"
    final_mix = audio_dir / "final_mix.mp3"

    # Combine stereo narration + ducked BGM
    subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            "-i",
            str(narration_mp3),
            "-i",
            str(bgm_wav),
            "-filter_complex",
            "[0:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,volume=1.0[v];"
            "[1:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,volume=0.42[m];"
            "[v][m]amix=inputs=2:duration=first:dropout_transition=2:normalize=0[out]",
            "-map",
            "[out]",
            str(raw_mix),
        ],
        capture_output=True,
        check=True,
    )

    # Two-pass EBU R128 loudnorm to hit -14 LUFS / -1.0 dBTP accurately
    p1 = subprocess.run(
        [
            ffmpeg_exe,
            "-i",
            str(raw_mix),
            "-af",
            f"loudnorm=I={TARGET_LUFS}:TP={MAX_TRUE_PEAK_DBTP}:LRA=11:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    jm = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.DOTALL)
    stats = json.loads(jm.group(0)) if jm else {}

    if stats.get("input_i") and stats.get("input_i") != "-inf":
        af = (
            f"loudnorm=I={TARGET_LUFS}:TP={MAX_TRUE_PEAK_DBTP}:LRA=11:"
            f"measured_I={stats['input_i']}:measured_LRA={stats['input_lra']}:"
            f"measured_TP={stats['input_tp']}:measured_thresh={stats['input_thresh']}:"
            f"offset={stats['target_offset']}:linear=true"
        )
    else:
        af = f"loudnorm=I={TARGET_LUFS}:TP={MAX_TRUE_PEAK_DBTP}:LRA=11"

    subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            "-i",
            str(raw_mix),
            "-af",
            af,
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            "-ar",
            "44100",
            str(final_mix),
        ],
        capture_output=True,
        check=True,
    )

    # Measure final mix loudness
    chk = subprocess.run(
        [
            ffmpeg_exe,
            "-i",
            str(final_mix),
            "-af",
            f"loudnorm=I={TARGET_LUFS}:TP={MAX_TRUE_PEAK_DBTP}:LRA=11:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    jm2 = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", chk.stderr, re.DOTALL)
    final_stats = json.loads(jm2.group(0)) if jm2 else {}
    print(
        f"Audio mastered -> {final_mix.name} | "
        f"Integrated: {final_stats.get('input_i', '?')} LUFS | "
        f"True Peak: {final_stats.get('input_tp', '?')} dBTP"
    )
    return final_stats

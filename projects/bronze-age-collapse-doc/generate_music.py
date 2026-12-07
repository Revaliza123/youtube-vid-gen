import json
import re
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, filtfilt

BASE_DIR = Path(__file__).resolve().parent
TIMELINE_PATH = BASE_DIR / "timeline.json"
AUDIO_DIR = BASE_DIR / "assets" / "audio"
OUTPUT_DIR = BASE_DIR / "output"

SR = 44100


def lowpass(data: np.ndarray, cutoff: float, order: int = 2) -> np.ndarray:
    nyq = 0.5 * SR
    b, a = butter(order, min(cutoff / nyq, 0.99), btype="low")
    return filtfilt(b, a, data)


def bandpass(data: np.ndarray, low: float, high: float, order: int = 2) -> np.ndarray:
    nyq = 0.5 * SR
    b, a = butter(order, [max(low / nyq, 0.001), min(high / nyq, 0.99)], btype="band")
    return filtfilt(b, a, data)


def make_low_strings_drone(n_samples: int, t: np.ndarray) -> np.ndarray:
    """Warm Anatolian low-string drone in D Phrygian/Hijaz (D2, A2, D3)."""
    freqs = [73.42, 110.00, 146.83]
    sig = np.zeros(n_samples, dtype=np.float32)
    for idx, f in enumerate(freqs):
        lfo = 0.65 + 0.35 * np.sin(2 * np.pi * (0.05 + idx * 0.014) * t + idx)
        s = (
            0.55 * np.sin(2 * np.pi * f * 0.998 * t)
            + 0.55 * np.sin(2 * np.pi * f * 1.002 * t)
            + 0.25 * np.sin(2 * np.pi * f * 2.0 * t)
            + 0.10 * np.sin(2 * np.pi * f * 3.0 * t)
        )
        sig += s * lfo * 0.28
    sig = lowpass(sig, 750.0, order=2).astype(np.float32)
    return np.stack([sig * 0.96 + 0.04 * np.roll(sig, 220), sig * 0.96 + 0.04 * np.roll(sig, -220)], axis=1)


def add_ney_flute(mix: np.ndarray, total_dur: float, rng: np.random.Generator) -> None:
    """Sparse, breathy Anatolian ney flute phrases in D Hijaz (D, Eb, F#, G, A, Bb, C, D)."""
    scale = [293.66, 311.13, 369.99, 392.00, 440.00, 466.16, 523.25, 587.33]
    cursor = 6.5
    while cursor < total_dur - 24.0:
        n_notes = int(rng.integers(3, 5))
        pos = cursor
        for k in range(n_notes):
            freq = float(rng.choice(scale))
            dur = float(rng.uniform(1.8, 3.0))
            i0 = int(pos * SR)
            i1 = min(int((pos + dur) * SR), len(mix))
            if i1 <= i0:
                break
            nt = np.arange(i1 - i0, dtype=np.float32) / SR
            vib = 1.0 + 0.0045 * np.sin(2 * np.pi * 4.5 * nt)
            tone = np.sin(2 * np.pi * freq * vib * nt) + 0.14 * np.sin(4 * np.pi * freq * vib * nt)
            breath = rng.normal(0, 0.055, size=len(nt)).astype(np.float32)
            breath = bandpass(breath, 500.0, 2000.0, order=1).astype(np.float32)
            env = np.sin(np.pi * nt / dur) ** 1.5
            sig = (tone * 0.05 + breath * 0.42) * env
            pan = 0.42 if k % 2 == 0 else 0.58
            mix[i0:i1, 0] += sig * (1.0 - pan)
            mix[i0:i1, 1] += sig * pan
            pos += dur * 0.88
        cursor += float(rng.uniform(18.0, 28.0))


def add_frame_drum(mix: np.ndarray, start_s: float, end_s: float) -> None:
    """Soft, deep Anatolian frame drum (bendir) pulse for tension sections."""
    cursor = start_s + 0.5
    beat_idx = 0
    while cursor < end_s - 1.5:
        i0 = int(cursor * SR)
        dur = 0.45
        i1 = min(int((cursor + dur) * SR), len(mix))
        if i1 <= i0:
            break
        nt = np.arange(i1 - i0, dtype=np.float32) / SR
        f0 = 78.0 if beat_idx % 2 == 0 else 92.0
        amp = 0.08 if beat_idx % 2 == 0 else 0.045
        drum = np.sin(2 * np.pi * f0 * np.exp(-3.5 * nt) * nt) * np.exp(-7.5 * nt) * amp
        mix[i0:i1, 0] += drum
        mix[i0:i1, 1] += drum
        cursor += 1.25 if beat_idx % 2 == 0 else 0.75
        beat_idx += 1


def main():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    total_dur = float(timeline["totalDuration"])
    n_samples = int(total_dur * SR)
    t = np.arange(n_samples, dtype=np.float32) / SR
    rng = np.random.default_rng(1274)

    print(f"Synthesizing {total_dur:.1f}s Anatolian ambient documentary score...")
    score = make_low_strings_drone(n_samples, t)
    add_ney_flute(score, total_dur, rng)

    # Subtle Anatolian plateau wind ambience
    noise = rng.normal(0, 0.022, size=n_samples).astype(np.float32)
    wind = bandpass(noise, 130.0, 560.0, order=1).astype(np.float32)
    score[:, 0] += wind * 0.35
    score[:, 1] += np.roll(wind, 350) * 0.35

    # Frame drum during Rise, Kadesh, Collapse
    for beat in timeline["beats"]:
        if beat["section"] in ("The storm arrives", "The Sea Peoples", "A perfect storm"):
            add_frame_drum(score, beat["startTime"], beat["endTime"])

    # Swells & calm 20s outro
    env = np.ones(n_samples, dtype=np.float32) * 0.85
    for beat in timeline["beats"]:
        if beat.get("swell"):
            i0 = int(beat["startTime"] * SR)
            i1 = min(int(beat["endTime"] * SR), n_samples)
            if i1 > i0:
                env[i0:i1] += 0.40 * np.sin(np.pi * np.linspace(0, 1, i1 - i0))

    # Last 20s outro gentle fade
    outro_start = max(0, n_samples - int(20.0 * SR))
    env[outro_start:] *= np.linspace(1.0, 0.35, n_samples - outro_start)
    fade_out = int(3.0 * SR)
    env[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)

    score[:, 0] *= env
    score[:, 1] *= env
    score = (score / (np.max(np.abs(score)) + 1e-6)) * 0.30

    score_wav = AUDIO_DIR / "music_bed.wav"
    wavfile.write(score_wav, SR, (np.clip(score, -1.0, 1.0) * 32767).astype(np.int16))

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    narration_wav = AUDIO_DIR / "narration_full.wav"
    raw_mix_wav = AUDIO_DIR / "raw_mix.wav"
    final_mix_mp3 = AUDIO_DIR / "final_mix.mp3"

    # Assemble narration at exact timestamps
    inputs = []
    filter_parts = []
    for idx, beat in enumerate(timeline["beats"]):
        inputs.extend(["-i", str(BASE_DIR / beat["audioFile"])])
        delay_ms = int(round(beat["startTime"] * 1000))
        filter_parts.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms},apad=whole_dur={total_dur:.3f}[a{idx}]")

    mix_labels = "".join(f"[a{i}]" for i in range(len(timeline["beats"])))
    filter_parts.append(f"{mix_labels}amix=inputs={len(timeline['beats'])}:normalize=0[narr]")

    print("Assembling narration track...")
    subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            *inputs,
            "-filter_complex",
            ";".join(filter_parts),
            "-map",
            "[narr]",
            "-ar",
            str(SR),
            "-ac",
            "2",
            str(narration_wav),
        ],
        check=True,
        capture_output=True,
    )

    # Duck music ~20 dB under voice (sidechaincompress with strong ratio & low threshold)
    print("Mixing narration + 20 dB ducked Anatolian score...")
    duck_filter = (
        "[0:a]volume=1.2[voice];"
        "[1:a]volume=0.35[music];"
        "[music][voice]sidechaincompress=threshold=0.008:ratio=12:attack=80:release=500[ducked];"
        "[voice][ducked]amix=inputs=2:normalize=0[out]"
    )
    subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            "-i",
            str(narration_wav),
            "-i",
            str(score_wav),
            "-filter_complex",
            duck_filter,
            "-map",
            "[out]",
            "-ar",
            str(SR),
            "-ac",
            "2",
            str(raw_mix_wav),
        ],
        check=True,
        capture_output=True,
    )

    # Two-pass loudnorm to exact -14.0 LUFS and <= -1.0 dBTP
    print("Measuring loudness (pass 1)...")
    p1 = subprocess.run(
        [
            ffmpeg_exe,
            "-i",
            str(raw_mix_wav),
            "-af",
            "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    json_match = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.DOTALL)
    if not json_match:
        raise RuntimeError(f"Could not parse loudnorm stats: {p1.stderr}")
    stats = json.loads(json_match.group(0))

    print("Applying two-pass loudnorm (-14.0 LUFS, -1.0 dBTP)...")
    af2 = (
        f"loudnorm=I=-14:TP=-1.0:LRA=11:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true:print_format=json"
    )
    p2 = subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            "-i",
            str(raw_mix_wav),
            "-af",
            af2,
            "-ar",
            "48000",
            "-b:a",
            "192k",
            str(final_mix_mp3),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    json_match2 = re.search(r"\{[^{}]*\"output_i\"[^{}]*\}", p2.stderr, re.DOTALL)
    out_stats = json.loads(json_match2.group(0)) if json_match2 else {}
    (AUDIO_DIR / "loudness_report.json").write_text(json.dumps(out_stats, indent=2), encoding="utf-8")
    print(f"Loudness Report -> Integrated: {out_stats.get('output_i')} LUFS, True Peak: {out_stats.get('output_tp')} dBTP")


if __name__ == "__main__":
    main()


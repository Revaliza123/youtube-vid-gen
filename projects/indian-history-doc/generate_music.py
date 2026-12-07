import json
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, filtfilt

BASE_DIR = Path(__file__).resolve().parent
TIMELINE_PATH = BASE_DIR / "timeline.json"
AUDIO_DIR = BASE_DIR / "assets" / "audio"

SR = 44100


def lowpass(data: np.ndarray, cutoff: float, order: int = 2) -> np.ndarray:
    nyq = 0.5 * SR
    b, a = butter(order, min(cutoff / nyq, 0.99), btype="low")
    return filtfilt(b, a, data)


def bandpass(data: np.ndarray, low: float, high: float, order: int = 2) -> np.ndarray:
    nyq = 0.5 * SR
    b, a = butter(order, [max(low / nyq, 0.001), min(high / nyq, 0.99)], btype="band")
    return filtfilt(b, a, data)


def make_tanpura_drone(n_samples: int, t: np.ndarray) -> np.ndarray:
    """Warm, meditative tanpura drone in D (D2, A2, D3, F#3 subtle)."""
    freqs = [73.42, 110.00, 146.83, 146.83 * 1.002]
    drone = np.zeros(n_samples, dtype=np.float32)
    for idx, f in enumerate(freqs):
        # Rich harmonic series with gentle decay for jivari warmth
        phase_lfo = 0.5 + 0.5 * np.sin(2 * np.pi * (0.06 + idx * 0.017) * t + idx)
        sig = np.zeros(n_samples, dtype=np.float32)
        for h in range(1, 7):
            amp = (1.0 / (h ** 1.35)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.09 * t + h))
            sig += amp * np.sin(2 * np.pi * f * h * t)
        drone += sig * (0.22 + 0.12 * phase_lfo)
    drone = lowpass(drone, 950.0, order=2).astype(np.float32)
    # Stereo spread
    left = drone * 0.95 + 0.05 * np.roll(drone, 180)
    right = drone * 0.95 + 0.05 * np.roll(drone, -180)
    return np.stack([left, right], axis=1)


def make_orchestral_pad(n_samples: int, t: np.ndarray) -> np.ndarray:
    """Soft orchestral string pad cycling through warm, cinematic D-minor/D-dorian chords."""
    chords = [
        [146.83, 220.00, 293.66, 329.63],  # Dsus2
        [123.47, 185.00, 220.00, 293.66],  # Bm7
        [196.00, 246.94, 293.66, 369.99],  # Gmaj7
        [110.00, 164.81, 220.00, 293.66],  # Asus4
    ]
    chord_dur = 16.0
    pad_l = np.zeros(n_samples, dtype=np.float32)
    pad_r = np.zeros(n_samples, dtype=np.float32)

    total_dur = n_samples / SR
    num_chords = int(np.ceil(total_dur / chord_dur))
    for c_idx in range(num_chords):
        c_start = c_idx * chord_dur
        c_end = min((c_idx + 1) * chord_dur, total_dur)
        i0 = int(c_start * SR)
        i1 = int(c_end * SR)
        if i1 <= i0:
            continue
        seg_t = t[i0:i1] - c_start
        seg_len = i1 - i0
        # Smooth crossfade envelope
        fade = int(min(3.5 * SR, seg_len // 3))
        env = np.ones(seg_len, dtype=np.float32)
        if fade > 0:
            env[:fade] = np.linspace(0.0, 1.0, fade) ** 1.5
            env[-fade:] = np.linspace(1.0, 0.0, fade) ** 1.5

        notes = chords[c_idx % len(chords)]
        seg_sig_l = np.zeros(seg_len, dtype=np.float32)
        seg_sig_r = np.zeros(seg_len, dtype=np.float32)
        for n_i, freq in enumerate(notes):
            # Subtle detuned ensemble
            s1 = np.sin(2 * np.pi * (freq * 0.9985) * seg_t)
            s2 = np.sin(2 * np.pi * (freq * 1.0015) * seg_t)
            s3 = 0.25 * np.sin(2 * np.pi * (freq * 2.0) * seg_t)
            pan = 0.35 + 0.3 * (n_i / max(len(notes) - 1, 1))
            seg_sig_l += (s1 + s2 + s3) * (1.0 - pan)
            seg_sig_r += (s1 + s2 + s3) * pan

        pad_l[i0:i1] += seg_sig_l * env * 0.14
        pad_r[i0:i1] += seg_sig_r * env * 0.14

    pad_l = lowpass(pad_l, 1200.0, order=2).astype(np.float32)
    pad_r = lowpass(pad_r, 1200.0, order=2).astype(np.float32)
    return np.stack([pad_l, pad_r], axis=1)


def add_bansuri_phrases(mix: np.ndarray, total_dur: float, rng: np.random.Generator) -> None:
    """Add sparse, breathy bansuri flute phrases in D major pentatonic (D, E, F#, A, B)."""
    scale = [293.66, 329.63, 369.99, 440.00, 493.88, 587.33]
    cursor = 8.0
    while cursor < total_dur - 12.0:
        # 3-4 note meditative phrase
        n_notes = int(rng.integers(3, 5))
        t_pos = cursor
        for k in range(n_notes):
            freq = float(rng.choice(scale))
            dur = float(rng.uniform(1.6, 2.8))
            i0 = int(t_pos * SR)
            i1 = min(int((t_pos + dur) * SR), len(mix))
            if i1 <= i0:
                break
            nt = np.arange(i1 - i0, dtype=np.float32) / SR
            vib = 1.0 + 0.004 * np.sin(2 * np.pi * 4.8 * nt)
            tone = np.sin(2 * np.pi * freq * vib * nt) + 0.12 * np.sin(4 * np.pi * freq * vib * nt)
            breath = rng.normal(0, 0.04, size=len(nt)).astype(np.float32)
            breath = bandpass(breath, 600.0, 2200.0, order=1).astype(np.float32)
            env = np.sin(np.pi * nt / dur) ** 1.4
            note_sig = (tone * 0.055 + breath * 0.35) * env
            pan = 0.42 if k % 2 == 0 else 0.58
            mix[i0:i1, 0] += note_sig * (1.0 - pan)
            mix[i0:i1, 1] += note_sig * pan
            t_pos += dur * 0.85
        cursor += float(rng.uniform(16.0, 26.0))


def add_temple_bell(mix: np.ndarray, time_sec: float) -> None:
    """Soft distant bronze temple bell harmonic chime."""
    dur = 5.5
    i0 = int(time_sec * SR)
    i1 = min(int((time_sec + dur) * SR), len(mix))
    if i1 <= i0:
        return
    nt = np.arange(i1 - i0, dtype=np.float32) / SR
    partials = [(587.33, 1.0, 1.1), (1174.66, 0.45, 1.6), (1760.0, 0.25, 2.2), (2489.0, 0.12, 3.0)]
    bell = np.zeros(len(nt), dtype=np.float32)
    for f, a, dec in partials:
        bell += a * np.sin(2 * np.pi * f * nt) * np.exp(-dec * nt)
    attack = np.minimum(nt / 0.02, 1.0)
    bell *= attack * 0.045
    mix[i0:i1, 0] += bell * 0.48
    mix[i0:i1, 1] += bell * 0.52


def main():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    total_dur = float(timeline["totalDuration"]) + 1.0
    n_samples = int(total_dur * SR)
    t = np.arange(n_samples, dtype=np.float32) / SR
    rng = np.random.default_rng(42)

    print(f"Synthesizing {total_dur:.1f}s ambient documentary score...")
    drone = make_tanpura_drone(n_samples, t)
    pad = make_orchestral_pad(n_samples, t)
    score = drone * 0.55 + pad * 0.85
    add_bansuri_phrases(score, total_dur, rng)

    # Subtle wind/ruins ambience
    noise = rng.normal(0, 0.025, size=n_samples).astype(np.float32)
    wind = bandpass(noise, 140.0, 620.0, order=1).astype(np.float32)
    wind_mod = 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t)
    score[:, 0] += wind * wind_mod * 0.35
    score[:, 1] += np.roll(wind, 400) * wind_mod * 0.35

    # Emotional swell envelope from timeline beats
    swell_env = np.ones(n_samples, dtype=np.float32) * 0.82
    for beat in timeline["beats"]:
        if beat.get("swell"):
            i0 = int(beat["startTime"] * SR)
            i1 = min(int(beat["endTime"] * SR), n_samples)
            if i1 > i0:
                seg_n = i1 - i0
                bump = np.sin(np.pi * np.linspace(0, 1, seg_n))
                swell_env[i0:i1] += 0.48 * bump
        if beat["section"] in ("Buddha and Mahavira", "The South and the Cholas", "The Vedic Age"):
            add_temple_bell(score, beat["startTime"] + 0.4)

    # Quiet reflective fade at ending
    end_beat = timeline["beats"][-1]
    e0 = int(end_beat["startTime"] * SR)
    e1 = n_samples
    if e1 > e0:
        swell_env[e0:e1] *= np.linspace(0.95, 0.25, e1 - e0)

    # Smooth overall fade in / fade out
    fade_in = int(2.0 * SR)
    fade_out = int(3.0 * SR)
    swell_env[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
    swell_env[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)

    score[:, 0] *= swell_env
    score[:, 1] *= swell_env

    # Normalize score safely
    peak = np.max(np.abs(score)) + 1e-6
    score = (score / peak) * 0.32
    score_wav = AUDIO_DIR / "music_bed.wav"
    wavfile.write(score_wav, SR, (np.clip(score, -1.0, 1.0) * 32767).astype(np.int16))
    print(f"Saved music bed to {score_wav}")

    # Build combined narration track + sidechain-ducked final mix via ffmpeg
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    narration_wav = AUDIO_DIR / "narration_full.wav"
    final_mix_wav = AUDIO_DIR / "final_mix.wav"

    # Concatenate/place each narration beat at exact startTime using ffmpeg adelay
    inputs = []
    filter_parts = []
    for idx, beat in enumerate(timeline["beats"]):
        mp3_path = BASE_DIR / beat["audioFile"]
        inputs.extend(["-i", str(mp3_path)])
        delay_ms = int(round(beat["startTime"] * 1000))
        filter_parts.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms},apad=whole_dur={total_dur:.3f}[a{idx}]")

    mix_labels = "".join(f"[a{i}]" for i in range(len(timeline["beats"])))
    filter_parts.append(f"{mix_labels}amix=inputs={len(timeline['beats'])}:normalize=0[narr]")
    filter_complex = ";".join(filter_parts)

    print("Assembling full narration track...")
    subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            *inputs,
            "-filter_complex",
            filter_complex,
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

    print("Mixing narration + ducked music bed...")
    duck_filter = (
        "[0:a]volume=1.15[voice];"
        "[1:a]volume=0.85[music];"
        "[music][voice]sidechaincompress=threshold=0.015:ratio=6:attack=120:release=600[ducked];"
        "[voice][ducked]amix=inputs=2:normalize=0,alimiter=limit=0.95[out]"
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
            str(final_mix_wav),
        ],
        check=True,
        capture_output=True,
    )
    print(f"Final audio mix ready: {final_mix_wav}")


if __name__ == "__main__":
    main()

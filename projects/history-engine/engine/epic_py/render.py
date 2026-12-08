"""Browser-free renderer for EpicDoc timelines: same timeline.json, same look, Python + ffmpeg.

Usage (from projects/history-engine):
    python -m engine.epic_py.render <episode_dir> [--scale 0.5] [--start 0] [--end N] [--workers 4] [--out file.mp4]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
import time
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

from .core import PALETTE, PUBLIC, clamp01, ease_out, ease_out_expo, hexc, paste, radial_alpha, ramp, text_tile
from .layout import T, draw_box

XFADE, DIP = 12, 10
NIGHT = hexc(PALETTE["night"])[:3]

_STATE: dict = {}


def _ffmpeg():
    try:
        from ..config import get_ffmpeg_exe
        return get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


# ------------------------------------------------------------------ overlays

SH = ((0, 2, 10, hexc("rgba(0,0,0,0.85)")), (0, 0, 2, hexc("rgba(0,0,0,0.9)")))


def roll_numbers(text, k):
    def rep(m):
        s = m.group(0)
        v = float(s.replace(",", ""))
        if v < 10:
            return s
        dec = len(s.split(".")[1]) if "." in s else 0
        out = f"{v * k:,.{dec}f}" if "," in s else f"{v * k:.{dec}f}"
        return out
    return re.sub(r"\d[\d,]*(\.\d+)?", rep, text)


def overlays(img: Image.Image, items, f, dur):
    from PIL import ImageDraw
    for o in items:
        at = o.get("at", 0.08) * dur
        k = ramp(f, at, at + 16, ease_out)
        out = 1 - ramp(f, dur - 10, dur)
        op = k * out
        if k <= 0 or op <= 0.003:
            continue
        kind = o.get("kind")
        if kind == "DATE":
            t = T(o["text"], "serif", 44, PALETTE["cream"], spacing=0.04, shadows=SH)
            y = 1080 - 110 - 10 - t.h
            draw_box(img, t.with_fx(opacity=op, dx=(1 - k) * -20), 110, y)
            w = t.w * ramp(f, at + 4, at + 24, ease_out)
            if w > 0:
                d = ImageDraw.Draw(img, "RGBA")
                d.rectangle([110, y + t.h + 8, 110 + w, y + t.h + 9], fill=hexc(PALETTE["gold"], op))
        elif kind == "NAMEPLATE":
            a = T(o["text"], "display", 50, PALETTE["cream"], shadows=SH)
            b = T(o["sub"], "serif", 34, PALETTE["gold"], italic=True, shadows=SH) if o.get("sub") else None
            h = a.h + (b.h if b else 0)
            y = 1080 - 120 - h
            d = ImageDraw.Draw(img, "RGBA")
            bh = h * k
            d.rectangle([110, y + h - bh, 113, y + h], fill=hexc(PALETTE["gold"], op))
            x = 110 + 4 + 22 + (1 - k) * -24
            draw_box(img, a.with_fx(opacity=op), x, y)
            if b:
                draw_box(img, b.with_fx(opacity=op), x, y + a.h)
        elif kind == "NUMBER":
            roll = ramp(f, at, at + dur * 0.5, ease_out_expo)
            a = T(roll_numbers(o["text"], roll), "display", 56, PALETTE["goldBright"], shadows=SH)
            draw_box(img, a.with_fx(opacity=op), 1920 - 110 - a.w, 100)
            if o.get("sub"):
                b = T(o["sub"], "serif", 30, PALETTE["cream"], italic=True, shadows=SH)
                draw_box(img, b.with_fx(opacity=op), 1920 - 110 - b.w, 100 + a.h)
        else:
            a = T(o["text"], "serif", 38, PALETTE["cream"], italic=True, shadows=SH, maxw=1800)
            draw_box(img, a.with_fx(opacity=op), 960 - a.w / 2, 90)


def subtitles(img, subs, g):
    from PIL import ImageDraw
    for s in subs:
        if s["from"] <= g < s["to"]:
            k = min(ramp(g, s["from"], s["from"] + 4), 1 - ramp(g, s["to"] - 4, s["to"]))
            t = T(s["text"], "serif", 40, "#ffffff", maxw=1500 - 44, lh=1.25)
            bw, bh = t.w + 44, t.h + 12
            x0, y0 = 960 - bw / 2, 1080 - 46 - bh
            lay = Image.new("RGBA", (int(bw) + 2, int(bh) + 2), (0, 0, 0, 0))
            ImageDraw.Draw(lay).rounded_rectangle([0, 0, bw, bh], radius=6, fill=(0, 0, 0, 115))
            draw_box(lay, t, 22, 6)
            paste(img, lay, x0, y0, k)
            return


# ------------------------------------------------------------------ beats

def beat_image(b, f, dur, W, H, base_dir):
    ty = b["type"]
    if ty == "MAP":
        from .mapr import render_map
        return render_map(b["map"], f, dur, W, H)
    if ty == "PAINTING":
        from .images import painting
        return painting(b["painting"], f, dur, W, H, base_dir, b["id"])
    if ty == "DIORAMA":
        from .images import diorama
        return diorama(b["diorama"], f, dur, W, H, base_dir, b["id"])
    if ty == "ARTEFACT":
        from .artefact import artefact
        return artefact(b["artefact"], f, dur, W, H, base_dir, b["id"])
    if ty == "CARD":
        from .cards import card
        return card(b["card"], f, dur, W, H, base_dir, b["id"])
    return Image.new("RGB", (W, H), NIGHT)


def plan(tl):
    beats = tl["beats"]
    out = []
    for i, b in enumerate(beats):
        nxt = beats[i + 1] if i + 1 < len(beats) else None
        dip_in = b.get("transitionIn") == "dip" or i == 0
        next_dip = nxt is None or nxt.get("transitionIn") == "dip"
        fade_in = not dip_in and b.get("transitionIn") != "cut"
        lead = min(XFADE, b["from"]) if fade_in else 0
        next_fades = nxt is not None and nxt.get("transitionIn") not in ("cut", "dip")
        tail = XFADE if next_fades else 0
        out.append(dict(b=b, start=b["from"] - lead, total=lead + b["dur"] + tail, lead=lead, dip_in=dip_in, dip_out=next_dip))
    return out


def envelope(p, f):
    op = 1.0
    if p["dip_in"]:
        op = min(op, clamp01(f / DIP))
    elif p["lead"] > 0:
        op = min(op, clamp01(f / p["lead"]))
    if p["dip_out"]:
        op = min(op, clamp01((p["total"] - f) / DIP))
    return op


@lru_cache(maxsize=4)
def _grain(i):
    g = Image.open(PUBLIC / f"epic/grain{i}.png").convert("RGBA")
    s = 1920 / g.width
    g = g.resize((1920, int(g.height * s)), Image.BILINEAR)
    t = (g.height - 1080) // 2
    a = np.asarray(g.crop((0, t, 1920, t + 1080)), np.float32) / 255
    return a[..., :3], a[..., 3:4] * 0.22


@lru_cache(maxsize=1)
def _vignette():
    return radial_alpha(1920, 1080, 0.5, 0.48, [(0, 0.0), (0.58, 0.0), (1.0, 0.55)])[..., None]


def finish(img: Image.Image, g: int) -> np.ndarray:
    b = np.asarray(img, np.float32) / 255
    gr, ga = _grain((g // 2) % 4)
    ov = np.where(b < 0.5, 2 * b * gr, 1 - 2 * (1 - b) * (1 - gr))
    b = b * (1 - ga) + ov * ga
    v = _vignette()
    b = b * (1 - v) + np.array([8, 5, 2], np.float32) / 255 * v
    return np.clip(b * 255 + 0.5, 0, 255).astype(np.uint8)


def frame(g: int) -> np.ndarray:
    tl, pl, base_dir = _STATE["tl"], _STATE["plan"], _STATE["base"]
    W, H = 1920, 1080
    act = [p for p in pl if p["start"] <= g < p["start"] + p["total"]]
    ops = [envelope(p, g - p["start"]) for p in act]
    first = 0
    for i in range(len(act) - 1, -1, -1):
        if ops[i] >= 0.999:
            first = i
            break
    canvas = Image.new("RGB", (W, H), NIGHT)
    for p, op in zip(act[first:], ops[first:]):
        if op <= 0.002:
            continue
        f = g - p["start"]
        im = beat_image(p["b"], f, p["total"], W, H, base_dir)
        if p["b"].get("overlays"):
            im = im.copy()
            overlays(im, p["b"]["overlays"], f, p["total"])
        canvas = im if op >= 0.999 else Image.blend(canvas, im, op)
    if _STATE.get("subs"):
        subtitles(canvas, tl.get("subtitles") or [], g)
    out = finish(canvas, g) if tl.get("look") != "light" else np.asarray(canvas)
    sc = _STATE.get("scale", 1.0)
    if sc != 1.0:
        out = np.asarray(Image.fromarray(out).resize((int(W * sc) // 2 * 2, int(H * sc) // 2 * 2), Image.LANCZOS))
    return out


def _init(state):
    _STATE.update(state)


def _chunk(args):
    a, b, path = args
    sc = _STATE.get("scale", 1.0)
    w, h = int(1920 * sc) // 2 * 2, int(1080 * sc) // 2 * 2
    cmd = [_ffmpeg(), "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{w}x{h}", "-r", str(_STATE["tl"]["fps"]), "-i", "-",
           "-c:v", "libx264", "-preset", _STATE.get("preset", "medium"), "-crf", str(_STATE.get("crf", 18)),
           "-pix_fmt", "yuv420p", "-x264-params", "keyint=60:min-keyint=60:scenecut=0", "-f", "mp4", path + ".part"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for g in range(a, b):
        p.stdin.write(frame(g).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"ffmpeg failed for chunk {path}")
    os.replace(path + ".part", path)
    return path, b - a, time.time() - t0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=None)
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--chunk", type=int, default=600)
    ap.add_argument("--out", default=None)
    ap.add_argument("--burn-subs", action="store_true")
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--narration", action="store_true", help="mix narration too (needs the voice files on disk)")
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--preset", default="medium")
    ap.add_argument("--still", type=int, default=None, help="write one PNG of this frame and exit")
    a = ap.parse_args(argv)

    ep = Path(a.episode).resolve()
    tl = json.loads((ep / "build" / "timeline.json").read_text())
    base = ep / "assets"
    state = dict(tl=tl, plan=plan(tl), base=base, scale=a.scale, subs=a.burn_subs, crf=a.crf, preset=a.preset)
    if a.still is not None:
        _init(state)
        out = Path(a.out or ep / "build" / f"still_{a.still}.png")
        Image.fromarray(frame(a.still)).save(out)
        print(out)
        return
    end = min(a.end or tl["durationInFrames"], tl["durationInFrames"])
    work = ep / "build" / "pyrender"
    work.mkdir(parents=True, exist_ok=True)
    jobs = []
    for s in range(a.start, end, a.chunk):
        e = min(end, s + a.chunk)
        jobs.append((s, e, str(work / f"chunk_{s:06d}_{e:06d}_{a.scale}.mp4")))
    todo = [j for j in jobs if not Path(j[2]).exists()]
    print(f"{end - a.start} frames, {len(jobs)} chunks ({len(jobs) - len(todo)} cached), {a.workers} workers", flush=True)
    t0 = time.time()
    done = 0
    with Pool(a.workers, initializer=_init, initargs=(state,)) as pool:
        for path, n, dt in pool.imap_unordered(_chunk_safe, todo):
            done += n
            el = time.time() - t0
            print(f"  {Path(path).name}: {n} f in {dt:.0f}s ({dt / n:.2f} s/f) | {done}/{sum(j[1]-j[0] for j in todo)} after {el / 60:.1f} min", flush=True)
    lst = work / f"concat_{a.start}_{end}_{a.scale}.txt"
    lst.write_text("".join(f"file '{j[2]}'\n" for j in jobs))
    silent = work / f"video_{a.start}_{end}_{a.scale}.mp4"
    subprocess.run([_ffmpeg(), "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", str(silent)], check=True)
    out = Path(a.out or ep / "build" / "epic_py.mp4")
    if a.no_audio:
        os.replace(silent, out)
    else:
        from .. import epic_audio
        total_s = tl["durationInFrames"] / tl["fps"]
        mixf = epic_audio.mix(ep, total_s, narration=a.narration, out=work / "mix.wav")
        audio = mixf
        if a.start or end < tl["durationInFrames"]:
            audio = work / f"mix_{a.start}_{end}.wav"
            subprocess.run([_ffmpeg(), "-y", "-hide_banner", "-loglevel", "error", "-ss", str(a.start / tl["fps"]),
                            "-t", str((end - a.start) / tl["fps"]), "-i", str(mixf), str(audio)], check=True)
        srt = ep / "build" / "subtitles.srt"
        epic_audio.mux(silent, audio, out, srt if (not a.start and end == tl["durationInFrames"] and srt.exists()) else None,
                       duration=(end - a.start) / tl["fps"])
    print(out, f"({(time.time() - t0) / 60:.1f} min)")


def _chunk_safe(job):
    try:
        return _chunk(job)
    except Exception as e:  # surface the frame error in the parent
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()

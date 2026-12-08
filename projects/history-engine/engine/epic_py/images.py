"""PAINTING and DIORAMA beats plus the particle layer (port of Painting.tsx and Particles.tsx)."""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .core import clamp01, ease_in_out, hash_str, lerp, load_image, radial_alpha, rand


def move_at(move, k, s):
    if move == "push_in":
        return lerp(1.04, 1.04 + 0.14 * s, k), 0.0, 0.0
    if move == "pull_out":
        return lerp(1.04 + 0.14 * s, 1.04, k), 0.0, 0.0
    if move == "pan_left":
        return 1.14, lerp(0.045, -0.045, k) * s, 0.0
    if move == "pan_right":
        return 1.14, lerp(-0.045, 0.045, k) * s, 0.0
    if move == "pan_up":
        return 1.14, 0.0, lerp(-0.04, 0.04, k) * s
    if move == "pan_down":
        return 1.14, 0.0, lerp(0.04, -0.04, k) * s
    if move == "drift":
        return lerp(1.08, 1.12, k), lerp(-0.015, 0.015, k) * s, lerp(0.01, -0.01, k) * s
    return 1.05, 0.0, 0.0


def plate(src: Image.Image, W, H, sc, tx, ty, focus, fill=(0, 0, 0)) -> Image.Image:
    """CSS `translate(tx*W, ty*H) scale(sc)` around transform-origin `focus`, for a W×H source."""
    ox, oy = focus[0] * W, focus[1] * H
    Tx, Ty = tx * W, ty * H
    # output p = T + O + sc*(q-O)  ->  q = (p - T - O)/sc + O
    a = 1 / sc
    coeffs = (a, 0, ox - (Tx + ox) * a, 0, a, oy - (Ty + oy) * a)
    sw, sh = src.size
    if (sw, sh) != (W, H):  # source supplied at higher resolution: rescale coefficients
        fx, fy = sw / W, sh / H
        coeffs = (coeffs[0] * fx, 0, coeffs[2] * fx, 0, coeffs[4] * fy, coeffs[5] * fy)
    return src.transform((W, H), Image.AFFINE, coeffs, resample=Image.BICUBIC, fillcolor=fill)


@lru_cache(maxsize=8)
def _fg_mask(W, H):
    y = np.arange(H, dtype=np.float32) / H
    m = np.clip((y - 0.58) / 0.20, 0, 1)
    return Image.fromarray(np.uint8(np.repeat(m[:, None], W, 1) * 255))


@lru_cache(maxsize=8)
def _warm_glow(W, H):
    a = radial_alpha(W, H, 0.5, 0.45, [(0, 0.10), (0.6, 0.0)])
    return a


@lru_cache(maxsize=8)
def _tilt_mask(W, H):
    y = np.arange(H, dtype=np.float32) / H
    m = np.interp(y, [0, 0.28, 0.72, 1.0], [1, 0, 0, 1])
    return Image.fromarray(np.uint8(np.repeat(m[:, None], W, 1) * 255))


def screen_add(img: Image.Image, rgb, alpha: np.ndarray) -> Image.Image:
    a = np.asarray(img, np.float32)
    c = np.array(rgb, np.float32)[None, None, :] * alpha[..., None]
    return Image.fromarray(np.clip(255 - (255 - a) * (255 - c) / 255, 0, 255).astype(np.uint8))


# ------------------------------------------------------------------ particles

@lru_cache(maxsize=64)
def _blob(w: int, h: int, rgb, a0: float):
    """radial-gradient(closest-side, rgba(rgb,a0), transparent) as an RGBA sprite."""
    w, h = max(2, w), max(2, h)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = np.sqrt(((xx + 0.5) / w * 2 - 1) ** 2 + ((yy + 0.5) / h * 2 - 1) ** 2)
    a = np.clip(1 - t, 0, 1) * a0
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[..., :3] = rgb
    rgba[..., 3] = np.uint8(a * 255)
    return Image.fromarray(rgba, "RGBA")


def particles(img: Image.Image, kinds, seed: int, f: float, strength: float = 1.0) -> None:
    """Draw the deterministic particle layer onto an RGB frame in place."""
    W, H = img.size
    S = W / 1920.0
    d = ImageDraw.Draw(img, "RGBA")
    glow = None
    for ki, kind in enumerate(kinds):
        base = seed * 101 + ki * 977
        if kind in ("dust", "embers", "sparks"):
            n = round((46 if kind == "dust" else 34 if kind == "embers" else 24) * strength)
            color = (255, 236, 200) if kind == "dust" else (255, 150, 60) if kind == "embers" else (255, 210, 120)
            for i in range(n):
                r0, r1, r2 = rand(base + i), rand(base + i * 7 + 1), rand(base + i * 13 + 2)
                depth = 0.4 + r2 * 0.9
                speed = (0.25 if kind == "dust" else 1.6 if kind == "embers" else 3.2) * depth
                life = 400 if kind == "dust" else 160 + r1 * 120
                age = (f + r0 * life) % life
                x = (r0 * 1920 + math.sin((f + i * 30) / (40 + r1 * 40)) * 40 * depth + (f * 0.15 * depth if kind == "dust" else 0)) % 1920
                if kind == "dust":
                    y = (r1 * 1080 + math.cos((f + i * 50) / 70) * 30 - f * 0.08 * depth + 1080) % 1080
                else:
                    y = 1080 + 20 - age * speed - r1 * 60
                size = (2 + 3 * depth) if kind == "dust" else (3 + 4 * depth) if kind == "embers" else (2 + 2 * depth)
                fade = 0.35 + 0.4 * math.sin((f + i * 17) / 25) ** 2 if kind == "dust" else math.sin(math.pi * age / life)
                al = (0.55 if kind == "dust" else 0.95) * fade
                X, Y, s = x * S, y * S, size * S
                if s < 1.2:
                    al *= s / 1.2
                    s = 1.2
                d.ellipse([X, Y, X + s, Y + s], fill=color + (int(255 * max(0, al)),))
                if kind != "dust":
                    if glow is None:
                        glow = Image.new("RGBA", (W // 4 + 1, H // 4 + 1), (0, 0, 0, 0))
                        gd = ImageDraw.Draw(glow)
                    gr = size * 1.6 * S / 4
                    cx, cy = (X + s / 2) / 4, (Y + s / 2) / 4
                    gd.ellipse([cx - gr, cy - gr, cx + gr, cy + gr], fill=color + (int(255 * 0.5 * max(0, fade)),))
        elif kind in ("smoke", "fog"):
            n = 7 if kind == "smoke" else 5
            for i in range(n):
                r0, r1 = rand(base + i), rand(base + i * 3 + 9)
                w = (600 if kind == "smoke" else 1500) * (0.7 + r1 * 0.6)
                h = w * 0.7 if kind == "smoke" else 260 + r1 * 200
                x = ((r0 * (1920 + w) + f * (0.4 + r1 * 0.6)) % (1920 + w)) - w
                y = 1080 * (0.1 + 0.6 * r1) - f * 0.25 if kind == "smoke" else 1080 * (0.45 + 0.45 * r1)
                spr = _blob(int(w * S), int(h * S), (60, 55, 50) if kind == "smoke" else (225, 220, 210),
                            (0.35 if kind == "smoke" else 0.22) * strength)
                img.paste(spr.convert("RGB"), (int(x * S), int(y * S)), spr.getchannel("A"))
        elif kind == "rain":
            ca, sa = math.cos(math.radians(8)), math.sin(math.radians(8))
            for i in range(int(math.ceil(90 * strength))):
                r0, r1 = rand(base + i), rand(base + i * 5)
                x = (r0 * 1920 + f * 3) % 1920
                y = ((r1 * 1080 + f * 38) % (1080 + 80)) - 80
                cx, cy = (x + 0.75) * S, (y + 23) * S
                dx, dy = -sa * 23 * S, ca * 23 * S
                d.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], fill=(210, 220, 235, 64), width=max(1, round(1.5 * S)))
    if glow is not None:
        g = glow.filter(ImageFilter.GaussianBlur(2.5)).resize((W, H), Image.BILINEAR)
        ga = np.asarray(g, np.float32)
        a = ga[..., 3:4] / 255.0
        base_ = np.asarray(img, np.float32)
        out = base_ + ga[..., :3] * a * 0.9  # additive-ish glow (box-shadow halo)
        img.paste(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)))


# ------------------------------------------------------------------ painting

def painting(spec, f, dur, W, H, base_dir, bid) -> Image.Image:
    k = ease_in_out(clamp01(f / max(1, dur + 12)))
    st = spec.get("strength", 1)
    mv = spec.get("move", "push_in")
    focus = spec.get("focus", [0.5, 0.5])
    src = load_image(str(base_dir / spec["image"]), W, H)
    zoom = spec.get("zoom", 1.0)  # >1 = a tighter cut-in on the same painting, centred on `focus`
    sc, tx, ty = move_at(mv, k, st)
    img = plate(src, W, H, sc * zoom, tx, ty, focus)
    if mv != "hold":
        fsc, ftx, fty = move_at(mv, k, st * 1.35)
        fg = plate(src, W, H, (fsc + 0.006) * zoom, ftx, fty, focus)
        img.paste(fg, (0, 0), _fg_mask(W, H))
    parts = spec.get("particles") or []
    flick = 0.06 * math.sin(f / 3.3) + 0.04 * math.sin(f / 1.7) if "embers" in parts else 0
    img = screen_add(img, (255, 190, 110), _warm_glow(W, H) * min(1.0, 1 + flick * 6))
    if parts:
        particles(img, parts, hash_str(bid) % 997, f)
    return img


def _homography(src_pts, dst_pts):
    """Coefficients for PIL PERSPECTIVE mapping output (dst) -> input (src)."""
    A, b = [], []
    for (x, y), (u, v) in zip(dst_pts, src_pts):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()


def diorama(spec, f, dur, W, H, base_dir, bid) -> Image.Image:
    S = W / 1920.0
    k = ease_in_out(clamp01(f / max(1, dur + 12)))
    g = spec.get("glide", "orbit_left")
    rx = lerp(18, 7, k) if g == "crane_down" else lerp(12, 9, k)
    ry = lerp(5, -5, k) if g == "orbit_left" else lerp(-5, 5, k) if g == "orbit_right" else 0.0
    tz = (lerp(0, 160, k) if g == "forward" else lerp(20, 90, k)) * S
    focus = spec.get("focus", [0.5, 0.55])
    EW, EH = 1.28 * W, 1.28 * H
    ex, ey = -0.14 * W, -0.10 * H
    ox, oy = ex + focus[0] * EW, ey + focus[1] * EH
    persp = 1400 * S
    px, py = 0.5 * W, 0.35 * H
    a, b = math.radians(rx), math.radians(ry)
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    dst = []
    for (u, v) in ((0, 0), (EW, 0), (EW, EH), (0, EH)):
        x, y, z = ex + u - ox, ey + v - oy, tz
        x, z = x * cb + z * sb, -x * sb + z * cb           # rotateY
        y, z = y * ca - z * sa, y * sa + z * ca            # rotateX
        x, y = x + ox, y + oy
        s = persp / (persp - z)
        dst.append((px + (x - px) * s, py + (y - py) * s))
    src = load_image(str(base_dir / spec["image"]), int(EW), int(EH))
    coeffs = _homography([(0, 0), (src.width, 0), (src.width, src.height), (0, src.height)], dst)
    img = src.transform((W, H), Image.PERSPECTIVE, coeffs, resample=Image.BICUBIC, fillcolor=(11, 8, 5))
    blurred = img.filter(ImageFilter.GaussianBlur(5 * S / 1.5))
    img.paste(blurred, (0, 0), _tilt_mask(W, H))
    particles(img, spec.get("particles") or ["dust"], hash_str(bid) % 991, f, 0.8)
    return img

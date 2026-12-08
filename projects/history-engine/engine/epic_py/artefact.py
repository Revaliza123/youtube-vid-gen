"""ARTEFACT beats: procedural tablets, seals and discs, the missing-photo plate, lights, marks and captions."""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from .core import (PALETTE, PUBLIC, clamp01, dashed, draw_path, ease_in_out, ease_out, hexc, lerp, load_image,
                   paste, radial_alpha, ramp, rand, svg_path, text_tile, xform)
from .images import plate
from .layout import T, col, draw_box

DW, DH = 1920, 1080
NIGHT_BG = (10, 7, 5)


# ------------------------------------------------------------------ helpers

def css_round_poly(w, h, rx, ry, n=24):
    """Polygon for a CSS border-radius box. rx/ry: (tl, tr, br, bl) in px."""
    pts = []
    corners = [  # (centre, start angle) going clockwise from top-left
        ((rx[0], ry[0]), math.pi, (rx[0], ry[0])),
        ((w - rx[1], ry[1]), 1.5 * math.pi, (rx[1], ry[1])),
        ((w - rx[2], h - ry[2]), 0.0, (rx[2], ry[2])),
        ((rx[3], h - ry[3]), 0.5 * math.pi, (rx[3], ry[3])),
    ]
    for (cx, cy), a0, (ax, ay) in corners:
        for i in range(n + 1):
            a = a0 + 0.5 * math.pi * i / n
            pts.append((cx + ax * math.cos(a), cy + ay * math.sin(a)))
    return pts


def pct_radii(w, h, xs, ys):
    return [w * v / 100 for v in xs], [h * v / 100 for v in ys]


def shape_mask(w, h, poly, ss=2) -> Image.Image:
    m = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(m).polygon([(x * ss, y * ss) for x, y in poly], fill=255)
    return m.resize((w, h), Image.LANCZOS)


def _shift(m: Image.Image, dx, dy):
    return ImageChops.offset(m, int(dx), int(dy))


def inset_shadow(m: Image.Image, dx, dy, blur, rgba):
    """Alpha layer (RGBA) of a CSS inset box-shadow for mask m."""
    pad = int(abs(dx) + abs(dy) + blur * 2 + 4)
    big = Image.new("L", (m.width + 2 * pad, m.height + 2 * pad), 0)
    big.paste(m, (pad + int(dx), pad + int(dy)))
    if blur > 0:
        big = big.filter(ImageFilter.GaussianBlur(blur / 2))
    inner = big.crop((pad, pad, pad + m.width, pad + m.height))
    a = (255 - np.asarray(inner, np.float32)) * np.asarray(m, np.float32) / 255 * (rgba[3] / 255)
    out = np.zeros((m.height, m.width, 4), np.uint8)
    out[..., :3] = rgba[:3]
    out[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def drop_shadow(m: Image.Image, dx, dy, blur, rgba, pad):
    big = Image.new("L", (m.width + 2 * pad, m.height + 2 * pad), 0)
    big.paste(m, (pad + int(dx), pad + int(dy)))
    big = big.filter(ImageFilter.GaussianBlur(blur / 2))
    a = np.asarray(big, np.float32) * rgba[3] / 255
    out = np.zeros((big.height, big.width, 4), np.uint8)
    out[..., :3] = rgba[:3]
    out[..., 3] = a.astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def _matrix_filter(img: Image.Image, M):
    a = np.asarray(img, np.float32)
    rgb = a[..., :3] @ np.array(M, np.float32).T
    a[..., :3] = rgb
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), img.mode)


def cold_filter(img):
    """grayscale(0.5) brightness(0.6) hue-rotate(170deg) saturate(0.6)."""
    def gray(a):
        return [[0.2126 + 0.7874 * (1 - a), 0.7152 - 0.7152 * (1 - a), 0.0722 - 0.0722 * (1 - a)],
                [0.2126 - 0.2126 * (1 - a), 0.7152 + 0.2848 * (1 - a), 0.0722 - 0.0722 * (1 - a)],
                [0.2126 - 0.2126 * (1 - a), 0.7152 - 0.7152 * (1 - a), 0.0722 + 0.9278 * (1 - a)]]

    def sat(s):
        return [[0.213 + 0.787 * s, 0.715 - 0.715 * s, 0.072 - 0.072 * s],
                [0.213 - 0.213 * s, 0.715 + 0.285 * s, 0.072 - 0.072 * s],
                [0.213 - 0.213 * s, 0.715 - 0.715 * s, 0.072 + 0.928 * s]]

    def hue(deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return [[0.213 + c * 0.787 - s * 0.213, 0.715 - c * 0.715 - s * 0.715, 0.072 - c * 0.072 + s * 0.928],
                [0.213 - c * 0.213 + s * 0.143, 0.715 + c * 0.285 + s * 0.140, 0.072 - c * 0.072 - s * 0.283],
                [0.213 - c * 0.213 - s * 0.787, 0.715 - c * 0.715 + s * 0.715, 0.072 + c * 0.928 + s * 0.072]]

    M = np.array(gray(0.5))
    M = np.diag([0.6] * 3) @ M
    M = np.array(hue(170)) @ M
    M = np.array(sat(0.6)) @ M
    return _matrix_filter(img, M)


@lru_cache(maxsize=4)
def _stand_bg():
    a = radial_alpha(DW, DH, 0.5, 0.45, [(0, 0.0), (0.7, 1.0)])
    c0, c1 = np.array([0x3a, 0x2b, 0x1c], np.float32), np.array([0x12, 0x0c, 0x07], np.float32)
    rgb = c0 * (1 - a[..., None]) + c1 * a[..., None]
    return Image.fromarray(rgb.astype(np.uint8))


@lru_cache(maxsize=4)
def _missing_bg():
    a = radial_alpha(DW, DH, 0.5, 0.38, [(0, 0.0), (0.72, 1.0)])
    c0, c1 = np.array([0x3b, 0x2e, 0x20], np.float32), np.array([0x0e, 0x0a, 0x06], np.float32)
    return Image.fromarray((c0 * (1 - a[..., None]) + c1 * a[..., None]).astype(np.uint8))


def _object(w, h, poly, fill_img, insets, drop):
    """Compose an object (RGBA, with padding for the drop shadow). Returns (img, pad)."""
    m = shape_mask(w, h, poly)
    pad = 140
    out = drop_shadow(m, drop[0], drop[1], drop[2], drop[3], pad)
    body = fill_img.convert("RGBA").resize((w, h)) if fill_img.size != (w, h) else fill_img.convert("RGBA")
    for ins in insets:
        body.alpha_composite(inset_shadow(m, *ins))
    body.putalpha(m)
    out.alpha_composite(body, (pad, pad))
    return out, pad


# ------------------------------------------------------------------ the objects

LINES_INK = hexc("rgba(58,33,15,0.92)")
TABLET_SHADOWS = ((2, 3, 0, hexc("rgba(255,214,160,0.45)")), (-1, -1, 1, hexc("rgba(20,8,0,0.6)")))


@lru_cache(maxsize=32)
def _tablet_base(lines, script, shape, tint):
    leaf = shape == "leaf"
    w, h = (1380, 420) if leaf else (900, 760)
    if leaf:
        rx, ry = pct_radii(w, h, (46, 54, 50, 50), (30, 26, 74, 70))
    else:
        rx, ry = pct_radii(w, h, (9, 11, 10, 12), (8, 9, 11, 10))
    poly = css_round_poly(w, h, rx, ry)
    clay = load_image(str(PUBLIC / "epic/clay.jpg"), w, h)
    obj, pad = _object(w, h, poly, clay,
                       [(-18, -24, 40, hexc("rgba(40,20,5,0.55)")), (14, 16, 30, hexc("rgba(255,220,170,0.25)"))],
                       (30, 40, 70, hexc("rgba(0,0,0,0.7)")))
    fam = "lina" if script == "lina" else "linb"
    fs = 78 if leaf else 86
    gap = 6 if leaf else 26
    padx = 120 if leaf else 80
    tiles = [text_tile(l, "serif", fs, 400, False, LINES_INK, 0.12, None, TABLET_SHADOWS) for l in lines]
    lh = [t.h + (0 if leaf else 8 + 2) for t in tiles]
    total = sum(lh) + gap * (len(lines) - 1)
    y = (h - total) / 2
    d = ImageDraw.Draw(obj)
    rows = []
    for t, hh in zip(tiles, lh):
        paste(obj, t.img, pad + padx - t.ox, pad + y - t.oy)
        if not leaf:
            yb = pad + y + hh - 1
            d.line([(pad + padx, yb), (pad + w - padx, yb)], fill=hexc("rgba(70,40,20,0.35)"), width=2)
        rows.append((pad + padx, pad + y + hh, w - 2 * padx))
        y += hh + gap
    if tint == "cold":
        obj = cold_filter(obj)
    return obj, pad, w, h, rows


def tablet(canvas, r, frame):
    obj, pad, w, h, rows = _tablet_base(tuple(r["lines"]), r.get("script", "linb"), r.get("shape", "page"), r.get("tint", "warm"))
    x0, y0 = (DW - w) / 2 - pad, (DH - h) / 2 - pad
    canvas.paste(obj, (int(x0), int(y0)), obj)
    u = r.get("underline")
    if u is not None and 0 <= u < len(rows):
        p = ramp(frame, 40, 70, ease_out)
        if p > 0:
            lx, ly, lw = rows[u]
            layer = Image.new("RGBA", (int(lw * p) + 60, 66), (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer)
            ld.rectangle([30, 30, 30 + lw * p, 36], fill=hexc(PALETTE["goldBright"], 0.9))
            g = layer.filter(ImageFilter.GaussianBlur(7))
            g.alpha_composite(layer)
            ld2 = ImageDraw.Draw(g)
            ld2.rectangle([30, 30, 30 + lw * p, 36], fill=hexc(PALETTE["gold"]))
            canvas.paste(g, (int(x0 + lx - 30), int(y0 + ly - 30 + 6 - 10)), g)


INDUS_SIGNS = {
    "jar": "M-14 -22 L14 -22 M-12 -22 Q-16 10 0 22 Q16 10 12 -22 M-20 -14 h6 M14 -14 h6",
    "fish": "M-16 0 Q0 -16 16 0 Q0 16 -16 0 M16 0 L24 -9 M16 0 L24 9",
    "ii": "M-6 -20 V20 M6 -20 V20",
    "iii": "M-12 -20 V20 M0 -20 V20 M12 -20 V20",
    "man": "M0 -22 a5 5 0 1 0 0.1 0 M0 -12 V8 M-12 -4 H12 M0 8 L-10 22 M0 8 L10 22",
    "wheel": "M0 0 m-16 0 a16 16 0 1 0 32 0 a16 16 0 1 0 -32 0 M-16 0 H16 M0 -16 V16",
    "cup": "M-14 -14 Q-14 16 0 16 Q14 16 14 -14",
}
ANIMALS = {
    "bull": "M-230 120 Q-200 20 -60 30 Q60 40 140 10 Q170 -40 220 -60 M220 -60 Q150 -150 120 -110 M140 10 Q200 40 190 110 M-200 110 V250 M-120 120 V250 M80 100 V250 M150 100 V250 M-230 120 Q-280 150 -260 230",
    "elephant": "M-240 200 V40 Q-220 -80 -40 -80 Q120 -80 170 0 Q220 60 210 230 M170 0 Q260 30 250 180 M-200 200 V260 M-80 120 V260 M60 120 V260 M150 120 V260",
    "tiger": "M-240 120 Q-200 20 -40 40 Q100 50 170 -20 Q230 -40 240 20 Q220 80 160 60 M-200 120 V250 M-110 120 V250 M80 100 V250 M150 90 V250 M-240 120 Q-300 60 -280 0 M-120 50 l20 40 M-60 50 l20 40 M0 50 l20 40 M60 40 l20 40",
}


def _stroke_layer(size, paths, ss=2):
    """Draw [(d, tx, ty, sc, width)] strokes with round caps at supersampling; returns an L mask."""
    m = Image.new("L", (size * ss, size * ss), 0)
    d = ImageDraw.Draw(m)
    for dstr, tx, ty, sc, wdt in paths:
        for pts, closed in svg_path(dstr):
            P = xform(pts, (tx + size / 2) * ss, (ty + size / 2) * ss, sc * ss)
            if closed:
                P = P + [P[0]]
            if len(P) < 2:
                continue
            w = max(1, int(round(wdt * ss)))
            d.line(P, fill=255, width=w, joint="curve")
            r = w / 2
            for q in (P[0], P[-1]):
                d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=255)
    return m.resize((size, size), Image.LANCZOS)


@lru_cache(maxsize=16)
def _seal_base(signs, animal):
    S = 760
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    rr = np.sqrt((xx - 0.35 * S) ** 2 + (yy - 0.30 * S) ** 2) / math.hypot(0.65 * S, 0.70 * S)
    stops = [0, 0.6, 1.0]
    cols = np.array([[0xe3, 0xdc, 0xcb], [0xb9, 0xad, 0x95], [0x8c, 0x81, 0x6c]], np.float32)
    rgb = np.stack([np.interp(rr, stops, cols[:, c]) for c in range(3)], -1)
    fill = Image.fromarray(rgb.astype(np.uint8))
    poly = css_round_poly(S, S, [26] * 4, [26] * 4)
    obj, pad = _object(S, S, poly, fill,
                       [(-20, -26, 40, hexc("rgba(40,30,10,0.55)")), (16, 16, 30, hexc("rgba(255,255,240,0.45)"))],
                       (30, 40, 80, hexc("rgba(0,0,0,0.75)")))
    paths = []
    for i, s in enumerate(signs):
        paths.append((INDUS_SIGNS.get(s, INDUS_SIGNS["ii"]), 220 - i * 110, -250, 2.1, 3.4 * 2.1))
    if animal in ANIMALS:
        paths.append((ANIMALS[animal], 0, 0, 1.0, 7))
    m = _stroke_layer(S, paths)
    lite = Image.new("RGBA", (S, S), hexc("rgba(255,250,230,0.5)")[:3] + (0,))
    lite.putalpha(m.point(lambda v: v * 128 // 255))
    obj.alpha_composite(lite, (pad + 3, pad + 4))
    ink = Image.new("RGBA", (S, S), (60, 45, 25, 0))
    ink.putalpha(m.point(lambda v: v * 217 // 255))
    obj.alpha_composite(ink, (pad, pad))
    return obj, pad


def seal(canvas, r, frame):
    signs = tuple(r.get("signs") or ["jar", "fish", "ii", "wheel", "cup"])
    obj, pad = _seal_base(signs, r.get("animal", "bull"))
    hi = r.get("highlight") or []
    x0, y0 = (DW - 760) / 2 - pad, (DH - 760) / 2 - pad
    if hi:
        obj = obj.copy()
        d = ImageDraw.Draw(obj, "RGBA")
        for i in hi:
            lit = ramp(frame, 20 + i * 6, 34 + i * 6)
            if lit > 0:
                cx, cy = pad + 380 + 220 - i * 110, pad + 380 - 250
                rr = 30 * 2.1
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(243, 213, 138, int(255 * 0.45 * lit)))
    canvas.paste(obj, (int(x0), int(y0)), obj)


@lru_cache(maxsize=2)
def _disc_base():
    S = 760
    poly = [(380 + 380 * math.cos(a), 380 + 380 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 240)]
    clay = load_image(str(PUBLIC / "epic/clay.jpg"), S, S)
    obj, pad = _object(S, S, poly, clay,
                       [(-22, -26, 50, hexc("rgba(40,20,5,0.6)")), (18, 18, 36, hexc("rgba(255,220,170,0.3)"))],
                       (30, 40, 80, hexc("rgba(0,0,0,0.8)")))
    ss = 2
    lay = Image.new("RGBA", (S * ss, S * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    sp = []
    for i in range(400):
        a = i * 0.05
        rr = 20 + a * 13.5
        if rr > 350:
            break
        sp.append(((380 + math.cos(a) * rr) * ss, (380 + math.sin(a) * rr) * ss))
    d.line(sp, fill=(60, 30, 10, 179), width=4 * ss, joint="curve")
    st = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    for i in range(120):
        a = i * 0.36
        rr = 40 + i * 2.6
        if rr > 330:
            break
        r = 9 + rand(i) * 6
        cx, cy = (380 + math.cos(a) * rr) * ss, (380 + math.sin(a) * rr) * ss
        sd.ellipse([cx - r * ss, cy - r * ss, cx + r * ss, cy + r * ss], fill=(70, 40, 15, 140))
    lay.alpha_composite(st)
    lay = lay.resize((S, S), Image.LANCZOS)
    obj.alpha_composite(lay, (pad, pad))
    return obj, pad


def disc(canvas):
    obj, pad = _disc_base()
    canvas.paste(obj, (int((DW - 760) / 2 - pad), int((DH - 760) / 2 - pad)), obj)


def stand(img_spec, frame) -> Image.Image:
    c = _stand_bg().copy()
    r = img_spec["render"]
    if r["kind"] == "tablet":
        tablet(c, r, frame)
    elif r["kind"] == "seal":
        seal(c, r, frame)
    else:
        disc(c)
    return c


@lru_cache(maxsize=32)
def _missing(title, museum):
    c = _missing_bg().copy()
    d = ImageDraw.Draw(c, "RGBA")
    bx0, by0 = (DW - 760) / 2, (DH - 470) / 2
    d.rounded_rectangle([bx0, by0, bx0 + 760, by0 + 470], radius=6, fill=(0, 0, 0, 64),
                        outline=hexc("rgba(217,178,95,0.55)"), width=2)
    items = [T(title, "serif", 52, PALETTE["cream"], maxw=680, lh=1.1)]
    if museum:
        items.append(T(museum, "serif", 30, "rgba(239,227,198,0.75)", italic=True))
    lab = T("Museum photo pending · licence check", "serif", 24, PALETTE["gold"], spacing=0.2, upper=True)
    from .layout import spacer
    b = col(items + [col([spacer(0, 18), lab])], gap=22)
    draw_box(c, b, DW / 2 - b.w / 2, DH / 2 - b.h / 2)
    return c


def missing(img_spec) -> Image.Image:
    return _missing(img_spec.get("title", ""), img_spec.get("museum") or "")


def inner(img_spec, frame, base_dir) -> Image.Image:
    """The untransformed 1920x1080 picture for one artefact image."""
    if img_spec.get("src"):
        p = base_dir / img_spec["src"]
        if p.exists():
            return load_image(str(p), DW, DH)  # TODO contain on radial bg
    if img_spec.get("render"):
        return stand(img_spec, frame)
    return missing(img_spec).copy()


def thumb(img_spec, w, h, frame, base_dir) -> Image.Image:
    """ArtefactThumb: the 1920x1080 stand scaled by min(w/1920, h/1080)*1.25, centred and cropped to w x h."""
    full = inner(img_spec, frame, base_dir)
    if img_spec.get("src"):
        return load_image(str(base_dir / img_spec["src"]), w, h)
    sc = min(w / DW, h / DH) * 1.25
    sm = full.resize((int(DW * sc), int(DH * sc)), Image.LANCZOS)
    l, t = (sm.width - w) // 2, (sm.height - h) // 2
    return sm.crop((l, t, l + w, t + h))


# ------------------------------------------------------------------ lights

def _lin_t(W, H, deg):
    a = math.radians(deg)
    dx, dy = math.sin(a), -math.cos(a)
    L = abs(W * dx) + abs(H * dy)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return ((xx - W / 2) * dx + (yy - H / 2) * dy) / L + 0.5


_T105 = None
_T90 = None


def _grad(t, stops):
    """stops: [(pos 0-1, (r,g,b,a))] -> rgb (H,W,3), a (H,W)."""
    ps = [s[0] for s in stops]
    rgb = np.stack([np.interp(t, ps, [s[1][c] for s in stops]) for c in range(3)], -1)
    a = np.interp(t, ps, [s[1][3] for s in stops])
    return rgb, a


def light(img: Image.Image, kind, k, frame) -> Image.Image:
    global _T105, _T90
    if not kind or kind == "none":
        return img
    W, H = img.size
    b = np.asarray(img, np.float32) / 255
    if kind in ("raking", "sweep"):
        if _T105 is None or _T105.shape != (H, W):
            _T105 = _lin_t(W, H, 105)
        x = lerp(-40, 140, k if kind == "sweep" else 0.3 + 0.4 * k) / 100
        rgb, a = _grad(_T105, [(x - 0.45, (0, 0, 0, 0.55)), (x, (1.0, 214 / 255, 150 / 255, 0.28)), (x + 0.45, (0, 0, 0, 0.5))])
        ov = np.where(b < 0.5, 2 * b * rgb, 1 - 2 * (1 - b) * (1 - rgb))
        out = b * (1 - a[..., None]) + ov * a[..., None]
    elif kind == "rim":
        a = radial_alpha(W, H, 0.5, 0.5, [(0, 0.0), (0.35, 0.0), (0.75, 0.85)]) * (0.6 + 0.4 * k)
        out = b * (1 - a[..., None])
    else:  # warm_to_cold, multiply
        if _T90 is None or _T90.shape != (H, W):
            _T90 = _lin_t(W, H, 90)
        cold = (20 / 255, 40 / 255, 70 / 255, 0.65 * k)
        rgb, a = _grad(_T90, [(0, cold), (lerp(0, 50, k) / 100, cold), (lerp(10, 75, k) / 100, (1.0, 190 / 255, 110 / 255, 0.18)), (1.0, (0, 0, 0, 0.35))])
        a = a * (0.9 + 0.1 * math.sin(frame / 20))
        out = b * (1 - a[..., None]) + b * rgb * a[..., None]
    return Image.fromarray(np.clip(out * 255, 0, 255).astype(np.uint8))


# ------------------------------------------------------------------ marks

def marks(img: Image.Image, ms, local, seg):
    W, H = img.size
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    col = hexc(PALETTE["goldBright"])
    any_ = False
    for m in ms:
        t0 = (m.get("t", 0.35)) * seg
        p = ramp(local, t0, t0 + 18, ease_out)
        x, y = m["x"] * W, m["y"] * H
        w, h = m.get("w", 0.15) * W, m.get("h", 0.1) * H
        kind = m.get("kind")
        if p <= 0:
            continue
        any_ = True
        if kind == "circle":
            n = max(2, int(120 * p))
            pts = [(x + w / 2 * math.cos(2 * math.pi * p * i / n), y + h / 2 * math.sin(2 * math.pi * p * i / n)) for i in range(n + 1)]
            d.line(pts, fill=col, width=6, joint="curve")
        elif kind == "underline":
            d.line([(x, y), (x + w * p, y)], fill=col, width=6)
        elif kind == "highlight":
            d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], radius=10, outline=col[:3] + (int(255 * p),), width=6)
        else:  # arrow_rtl
            tip = x + w - w * p
            d.line([(x + w, y), (tip, y)], fill=col, width=6)
            d.line([(tip + 22, y - 14), (tip, y), (tip + 22, y + 14)], fill=col, width=6, joint="curve")
    if not any_:
        return
    g = Image.new("RGBA", (W, H), hexc(PALETTE["gold"])[:3] + (0,))
    g.putalpha(lay.getchannel("A").filter(ImageFilter.GaussianBlur(5)))
    img.paste(g.convert("RGB"), (0, 0), g)
    img.paste(lay.convert("RGB"), (0, 0), lay)


# ------------------------------------------------------------------ the beat

def artefact(spec, f, dur, W, H, base_dir, bid) -> Image.Image:
    imgs = spec["images"]
    n = len(imgs)
    seg = dur / n
    idx = min(n - 1, int(f // seg))
    local = f - idx * seg
    im = imgs[idx]
    k = ease_in_out(clamp01(local / max(1, seg + 8)))
    mv = spec.get("move", "push_in")
    sc = lerp(1.2, 1.04, k) if mv == "pull_out" else 1.03 if mv == "hold" else lerp(1.04, 1.2, k)
    tx = lerp(0.04, -0.04, k) if mv == "pan_left" else lerp(-0.04, 0.04, k) if mv == "pan_right" else 0
    ty = lerp(0.04, -0.04, k) if mv == "pan_down" else lerp(-0.04, 0.04, k) if mv == "pan_up" else 0
    focus = im.get("focus", [0.5, 0.5])
    photo = bool(im.get("src")) and (base_dir / im["src"]).exists()
    pic = inner(im, local, base_dir)
    if spec.get("marks"):
        pic = pic.copy()
        marks(pic, spec["marks"], local, seg)
    out = plate(pic, W, H, sc, tx, ty, focus, fill=NIGHT_BG)
    out = light(out, spec.get("light") or ("raking" if photo else "none"), k, f)
    cap = " · ".join(str(v) for v in (im.get("title"), im.get("museum"), im.get("credit"), im.get("licence")) if v)
    if cap:
        S = W / DW
        o = ramp(local, 8, 22)
        if o > 0:
            sh = ((0, 2, 6, hexc("rgba(0,0,0,0.8)")),)
            a = text_tile(cap, "serif", 25 * S, 400, True, hexc("rgba(239,227,198,0.82)"), 0.0, None, sh)
            parts = [a]
            if not photo and im.get("render"):
                parts.append(text_tile(" · illustration", "serif", 25 * S, 400, False, hexc(PALETTE["gold"]), 0.0, None, sh))
            x = W - 70 * S - sum(p.w for p in parts)
            y = H - 64 * S - a.h
            for p in parts:
                paste(out, p.img, x - p.ox, y - p.oy, o)
                x += p.w + 5 * S
    if spec.get("fadeToBlack"):
        fb = ramp(f, dur * 0.6, dur)
        if fb > 0:
            out = Image.blend(out, Image.new("RGB", out.size, (0, 0, 0)), fb)
    return out

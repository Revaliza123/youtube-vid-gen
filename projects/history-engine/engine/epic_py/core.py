"""Shared helpers: easing, fonts, text tiles, SVG paths, compositing."""
from __future__ import annotations

import math
import os
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from ..config import REMOTION_DIR

PUBLIC = REMOTION_DIR / "public"
FONTSOURCE = REMOTION_DIR / "node_modules" / "@fontsource"

# ------------------------------------------------------------------ maths


def clamp01(v: float) -> float:
    return 0.0 if v < 0 else 1.0 if v > 1 else v


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def ease_out(t: float) -> float:  # Easing.out(Easing.cubic)
    return 1 - (1 - t) ** 3


def ease_in_out(t: float) -> float:  # Easing.inOut(Easing.cubic)
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def ease_out_expo(t: float) -> float:  # Easing.out(Easing.exp)
    return 1 - 2 ** (-10 * t) if t < 1 else 1.0


def ramp(f: float, a: float, b: float, ease=ease_in_out) -> float:
    if b <= a:
        return 1.0 if f >= a else 0.0
    return ease(clamp01((f - a) / (b - a)))


def interp(f: float, xs, ys) -> float:
    return float(np.interp(f, xs, ys))


def rand(seed: float) -> float:
    x = math.sin(seed * 12.9898 + 78.233) * 43758.5453
    return x - math.floor(x)


def hash_str(s: str) -> int:
    h = 2166136261
    b = s.encode("utf-16-le")
    for i in range(0, len(b), 2):
        h ^= int.from_bytes(b[i:i + 2], "little")
        h = (h * 16777619) & 0xFFFFFFFF
    if h >= 2 ** 31:
        h -= 2 ** 32
    return abs(h)


def hexc(c: str, a: float = 1.0) -> tuple[int, int, int, int]:
    c = c.strip()
    if c.startswith("rgba") or c.startswith("rgb"):
        nums = [float(x) for x in re.findall(r"[\d.]+", c)]
        al = nums[3] if len(nums) > 3 else 1.0
        return int(nums[0]), int(nums[1]), int(nums[2]), int(round(255 * al * a))
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), int(round(255 * a))


PALETTE = {
    "ink": "#3b2a1a",
    "gold": "#d9b25f",
    "goldBright": "#f3d58a",
    "amber": "#d98a2b",
    "green": "#5f8f4e",
    "blue": "#3f6f9a",
    "red": "#a3352a",
    "cream": "#efe3c6",
    "sea": "#8fa7a0",
    "night": "#120d08",
}
GOLD = PALETTE["gold"]
CREAM = PALETTE["cream"]
INK = PALETTE["ink"]

# ------------------------------------------------------------------ fonts

SYMBOL_FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/Library/Fonts/Arial Unicode.ttf",
    "C:/Windows/Fonts/seguisym.ttf",
    "C:/Windows/Fonts/arial.ttf",
]


def _subset(ch: str) -> str:
    o = ord(ch)
    if 0x10000 <= o <= 0x100FF:
        return "linb"
    if 0x10600 <= o <= 0x1077F:
        return "lina"
    if o <= 0xFF or 0x2000 <= o <= 0x206F or o in (0x131, 0x152, 0x153, 0x2C6, 0x2DA, 0x2DC, 0x20AC, 0x2122, 0x2212):
        return "latin"
    if 0x100 <= o <= 0x24F or 0x1E00 <= o <= 0x1EFF:
        return "latin-ext"
    if 0x370 <= o <= 0x3FF:
        return "greek"
    if 0x1F00 <= o <= 0x1FFF:
        return "greek-ext"
    return "sym"


def _font_file(family: str, weight: int, italic: bool, subset: str) -> str:
    st = "italic" if italic else "normal"
    if subset == "linb":
        return str(FONTSOURCE / "noto-sans-linear-b/files/noto-sans-linear-b-linear-b-400-normal.woff2")
    if subset == "lina":
        return str(FONTSOURCE / "noto-sans-linear-a/files/noto-sans-linear-a-linear-a-400-normal.woff2")
    if subset == "sym":
        for p in SYMBOL_FONTS:
            if os.path.exists(p):
                return p
        subset = "latin"
    if family == "display" and subset in ("latin", "latin-ext"):
        w = 600 if weight >= 550 else 400
        return str(FONTSOURCE / f"cinzel/files/cinzel-{subset}-{w}-normal.woff2")
    if family == "fell" and subset == "latin":
        return str(FONTSOURCE / f"im-fell-english/files/im-fell-english-latin-400-{st}.woff2")
    w = min(800, max(400, int(round(weight / 100.0)) * 100))
    return str(FONTSOURCE / f"eb-garamond/files/eb-garamond-{subset}-{w}-{st}.woff2")


@lru_cache(maxsize=512)
def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, max(1, size))


def runs_of(text: str, family: str, weight: int, italic: bool):
    out: list[tuple[str, str]] = []
    for ch in text:
        p = _font_file(family, weight, italic, _subset(ch))
        if out and out[-1][1] == p:
            out[-1] = (out[-1][0] + ch, p)
        else:
            out.append((ch, p))
    return out


class TextTile:
    __slots__ = ("img", "ox", "oy", "w", "h", "asc")

    def __init__(self, img, ox, oy, w, h, asc):
        self.img, self.ox, self.oy, self.w, self.h, self.asc = img, ox, oy, w, h, asc


@lru_cache(maxsize=6000)
def text_tile(
    text: str,
    family: str = "serif",
    size: float = 40,
    weight: int = 400,
    italic: bool = False,
    fill: tuple = (239, 227, 198, 255),
    spacing: float = 0.0,
    stroke: tuple | None = None,  # (width_px, rgba)
    shadows: tuple = (),  # ((dx, dy, blur, rgba), ...)
    glow: tuple | None = None,  # (blur, rgba)
    colors: tuple | None = None,  # per character fill override
) -> TextTile:
    """Render one line of text. (ox, oy) is the top-left of the CSS line box inside the tile."""
    isz = max(1, int(round(size)))
    base = font(_font_file(family, weight, italic, "latin"), isz)
    asc, desc = base.getmetrics()
    runs = runs_of(text, family, weight, italic)
    sp = spacing * size
    adv = []
    for s, p in runs:
        f = font(p, isz)
        for ch in s:
            adv.append((ch, f, f.getlength(ch) + sp))
    width = sum(a for _, _, a in adv)
    if not spacing and len(runs) == 1:
        width = font(runs[0][1], isz).getlength(text)
    sw = stroke[0] if stroke else 0
    blur = max([s[2] for s in shadows] + [glow[0] if glow else 0] + [0])
    offs = max([abs(s[0]) + abs(s[1]) for s in shadows] + [0])
    pad = int(math.ceil(sw + 2.5 * blur + offs + 0.25 * isz + 4))
    W = int(math.ceil(width)) + 2 * pad
    H = asc + desc + 2 * pad
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    x = pad
    y = pad + asc
    for i, (ch, f, a) in enumerate(adv):
        col = colors[i] if colors and i < len(colors) and colors[i] else fill
        if sw:
            ld.text((x, y), ch, font=f, fill=col, anchor="ls", stroke_width=int(round(sw)), stroke_fill=stroke[1])
        else:
            ld.text((x, y), ch, font=f, fill=col, anchor="ls")
        md.text((x, y), ch, font=f, fill=255, anchor="ls")
        x += a
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for dx, dy, bl, rgba in shadows:
        sh = mask if not sw else layer.getchannel("A")
        if bl > 0.3:
            sh = sh.filter(ImageFilter.GaussianBlur(bl / 2))
        col = Image.new("RGBA", (W, H), rgba[:3] + (0,))
        col.putalpha(sh.point(lambda v, a=rgba[3]: v * a // 255))
        _shift_composite(out, col, dx, dy)
    if glow:
        g = mask.filter(ImageFilter.GaussianBlur(glow[0] / 2))
        col = Image.new("RGBA", (W, H), glow[1][:3] + (0,))
        col.putalpha(g.point(lambda v, a=glow[1][3]: min(255, v * a * 2 // 255)))
        out.alpha_composite(col)
    out.alpha_composite(layer)
    return TextTile(out, pad, pad, width, asc + desc, asc)


def _shift_composite(dst: Image.Image, src: Image.Image, dx: float, dy: float) -> None:
    dx, dy = int(round(dx)), int(round(dy))
    W, H = src.size
    box = (max(0, -dx), max(0, -dy), min(W, W - dx), min(H, H - dy))
    part = src.crop(box)
    dst.alpha_composite(part, (max(0, dx), max(0, dy)))


# ------------------------------------------------------------------ compositing


def paste(dst: Image.Image, tile: Image.Image, x: float, y: float, opacity: float = 1.0, blur: float = 0.0) -> None:
    """Alpha-composite an RGBA tile onto an RGB or RGBA image at (x, y) with clipping."""
    if opacity <= 0.003:
        return
    t = tile
    if blur > 0.4:
        t = t.filter(ImageFilter.GaussianBlur(blur / 2))
    x, y = int(round(x)), int(round(y))
    W, H = dst.size
    tw, th = t.size
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + tw), min(H, y + th)
    if x1 <= x0 or y1 <= y0:
        return
    if (x0, y0, x1, y1) != (x, y, x + tw, y + th):
        t = t.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    a = t.getchannel("A")
    if opacity < 0.997:
        a = a.point(lambda v, o=opacity: int(v * o + 0.5))
    if dst.mode == "RGBA":
        t2 = t.copy()
        t2.putalpha(a)
        dst.alpha_composite(t2, (x0, y0))
    else:
        dst.paste(t.convert("RGB"), (x0, y0), a)


def scale_tile(tile: Image.Image, s: float) -> Image.Image:
    if abs(s - 1) < 1e-3:
        return tile
    w, h = tile.size
    return tile.resize((max(1, int(round(w * s))), max(1, int(round(h * s)))), Image.BILINEAR)


def place_text(dst, tt: TextTile, x: float, y: float, anchor: str = "lt", opacity: float = 1.0, blur: float = 0.0,
               scale: float = 1.0, dx: float = 0.0, dy: float = 0.0) -> None:
    """anchor: horizontal l/m/r, vertical t (top of line box) / s (baseline) / m (middle of line box)."""
    w = tt.w * scale
    hx = {"l": 0, "m": w / 2, "r": w}[anchor[0]]
    if anchor[1] == "t":
        vy = 0
    elif anchor[1] == "s":
        vy = tt.asc * scale
    else:
        vy = tt.h * scale / 2
    img = scale_tile(tt.img, scale) if scale != 1 else tt.img
    paste(dst, img, x - hx - tt.ox * scale + dx, y - vy - tt.oy * scale + dy, opacity, blur)


@lru_cache(maxsize=64)
def load_image(path: str, w: int, h: int, mode: str = "RGB") -> Image.Image:
    """Image scaled like CSS object-fit: cover."""
    im = Image.open(path).convert(mode)
    iw, ih = im.size
    s = max(w / iw, h / ih)
    nw, nh = max(w, int(round(iw * s))), max(h, int(round(ih * s)))
    im = im.resize((nw, nh), Image.LANCZOS)
    l, t = (nw - w) // 2, (nh - h) // 2
    return im.crop((l, t, l + w, t + h))


def radial_alpha(w: int, h: int, cx: float, cy: float, stops, rx: float | None = None, ry: float | None = None) -> np.ndarray:
    """Alpha (float32 HxW) of a CSS ellipse radial gradient; stops = [(pos, alpha), ...]; default size farthest-corner."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    px, py = cx * w, cy * h
    if rx is None:
        fx = max(px, w - px)
        fy = max(py, h - py)
        rx, ry = fx * math.sqrt(2), fy * math.sqrt(2)
    d = np.sqrt(((xx - px) / rx) ** 2 + ((yy - py) / ry) ** 2)
    return np.interp(d, [s[0] for s in stops], [s[1] for s in stops]).astype(np.float32)


# ------------------------------------------------------------------ SVG paths

_TOK = re.compile(r"[MmLlHhVvCcQqAaZzSsTt]|-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?")


def _arc(x1, y1, rx, ry, phi, fa, fs, x2, y2, n=16):
    if rx == 0 or ry == 0:
        return [(x2, y2)]
    phi = math.radians(phi)
    cp, sp = math.cos(phi), math.sin(phi)
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    x1p, y1p = cp * dx + sp * dy, -sp * dx + cp * dy
    rx, ry = abs(rx), abs(ry)
    lam = (x1p ** 2) / (rx ** 2) + (y1p ** 2) / (ry ** 2)
    if lam > 1:
        rx *= math.sqrt(lam)
        ry *= math.sqrt(lam)
    num = rx * rx * ry * ry - rx * rx * y1p * y1p - ry * ry * x1p * x1p
    den = rx * rx * y1p * y1p + ry * ry * x1p * x1p
    co = math.sqrt(max(0, num / den)) if den else 0
    if fa == fs:
        co = -co
    cxp, cyp = co * rx * y1p / ry, -co * ry * x1p / rx
    cx = cp * cxp - sp * cyp + (x1 + x2) / 2
    cy = sp * cxp + cp * cyp + (y1 + y2) / 2

    def ang(ux, uy, vx, vy):
        a = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        return a

    t1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dt = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not fs and dt > 0:
        dt -= 2 * math.pi
    elif fs and dt < 0:
        dt += 2 * math.pi
    pts = []
    for i in range(1, n + 1):
        t = t1 + dt * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cp * x - sp * y + cx, sp * x + cp * y + cy))
    return pts


@lru_cache(maxsize=256)
def svg_path(d: str, n: int = 14):
    """Parse an SVG path into polylines: list of (points, closed)."""
    toks = _TOK.findall(d)
    i = 0
    out = []
    cur: list = []
    x = y = sx = sy = 0.0
    cmd = None

    def num():
        nonlocal i
        v = float(toks[i])
        i += 1
        return v

    while i < len(toks):
        t = toks[i]
        if re.match(r"[A-Za-z]", t):
            cmd = t
            i += 1
            if cmd in "Zz":
                if cur:
                    out.append((cur, True))
                cur = []
                x, y = sx, sy
                continue
        if cmd in "Mm":
            nx, ny = num(), num()
            if cmd == "m":
                nx += x
                ny += y
            if cur:
                out.append((cur, False))
            x, y = nx, ny
            sx, sy = x, y
            cur = [(x, y)]
            cmd = "L" if cmd == "M" else "l"
        elif cmd in "Ll":
            nx, ny = num(), num()
            if cmd == "l":
                nx += x
                ny += y
            x, y = nx, ny
            cur.append((x, y))
        elif cmd in "Hh":
            nx = num()
            x = nx + (x if cmd == "h" else 0)
            cur.append((x, y))
        elif cmd in "Vv":
            ny = num()
            y = ny + (y if cmd == "v" else 0)
            cur.append((x, y))
        elif cmd in "Cc":
            c = [num() for _ in range(6)]
            if cmd == "c":
                c = [c[0] + x, c[1] + y, c[2] + x, c[3] + y, c[4] + x, c[5] + y]
            for k in range(1, n + 1):
                tt = k / n
                a, b, cc, dd = (1 - tt) ** 3, 3 * (1 - tt) ** 2 * tt, 3 * (1 - tt) * tt * tt, tt ** 3
                cur.append((a * x + b * c[0] + cc * c[2] + dd * c[4], a * y + b * c[1] + cc * c[3] + dd * c[5]))
            x, y = c[4], c[5]
        elif cmd in "Qq":
            c = [num() for _ in range(4)]
            if cmd == "q":
                c = [c[0] + x, c[1] + y, c[2] + x, c[3] + y]
            for k in range(1, n + 1):
                tt = k / n
                a, b, cc = (1 - tt) ** 2, 2 * (1 - tt) * tt, tt * tt
                cur.append((a * x + b * c[0] + cc * c[2], a * y + b * c[1] + cc * c[3]))
            x, y = c[2], c[3]
        elif cmd in "Aa":
            rx, ry, phi, fa, fs, nx, ny = num(), num(), num(), num(), num(), num(), num()
            if cmd == "a":
                nx += x
                ny += y
            cur.extend(_arc(x, y, rx, ry, phi, int(fa), int(fs), nx, ny, max(8, n)))
            x, y = nx, ny
        else:
            i += 1
    if cur:
        out.append((cur, False))
    return out


def xform(pts, tx=0.0, ty=0.0, sx=1.0, sy=None, rot=0.0):
    sy = sx if sy is None else sy
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [(tx + (px * sx) * c - (py * sy) * s, ty + (px * sx) * s + (py * sy) * c) for px, py in pts]


def draw_path(draw: ImageDraw.ImageDraw, d: str, tx=0.0, ty=0.0, sc=1.0, rot=0.0, fill=None, stroke=None, width=1.0, sy=None):
    for pts, closed in svg_path(d):
        P = xform(pts, tx, ty, sc, sy, rot)
        if len(P) < 2:
            continue
        if fill is not None and (closed or len(P) > 2):
            draw.polygon(P, fill=fill)
        if stroke is not None:
            w = max(1, int(round(width)))
            if closed:
                P = P + [P[0]]
            draw.line(P, fill=stroke, width=w, joint="curve")
            if w >= 3:
                r = w / 2
                for q in (P[0], P[-1]):
                    draw.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=stroke)


def dashed(points, dash: float, gap: float, phase: float = 0.0):
    """Split a polyline into dash segments."""
    out = []
    pos = -phase
    seg_on = True
    remaining = dash
    cur = [points[0]]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        t = 0.0
        while L - t > remaining:
            t += remaining
            q = (x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L)
            if seg_on:
                cur.append(q)
                out.append(cur)
            cur = [q]
            seg_on = not seg_on
            remaining = dash if seg_on else gap
        remaining -= L - t
        if seg_on:
            cur.append((x1, y1))
        else:
            cur = [(x1, y1)]
    if seg_on and len(cur) > 1:
        out.append(cur)
    return out


def arr(img: Image.Image) -> np.ndarray:
    return np.asarray(img, dtype=np.float32)


def to_img(a: np.ndarray) -> Image.Image:
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

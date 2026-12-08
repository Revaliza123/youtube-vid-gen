"""A tiny box layout for cards and plates: text blocks, rows, columns and per-item reveal effects.

Everything is laid out at the design size of 1920x1080.
"""
from __future__ import annotations

from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter

from .core import font, hexc, paste, runs_of, scale_tile, text_tile, _font_file


class Box:
    """An RGBA image whose layout box starts at (ox, oy) inside it and measures w x h."""
    __slots__ = ("img", "ox", "oy", "w", "h", "fx")

    def __init__(self, img, ox, oy, w, h, fx=None):
        self.img, self.ox, self.oy, self.w, self.h = img, ox, oy, w, h
        self.fx = fx or {}

    def with_fx(self, **fx):
        return Box(self.img, self.ox, self.oy, self.w, self.h, {**self.fx, **fx})


def spacer(w=0, h=0) -> Box:
    return Box(Image.new("RGBA", (1, 1), (0, 0, 0, 0)), 0, 0, w, h)


def line_width(text, family="serif", size=40, weight=400, italic=False, spacing=0.0) -> float:
    isz = max(1, int(round(size)))
    sp = spacing * size
    w = 0.0
    for s, p in runs_of(text, family, weight, italic):
        f = font(p, isz)
        if sp:
            w += sum(f.getlength(ch) + sp for ch in s)
        else:
            w += f.getlength(s)
    return w


def wrap(text, maxw, **kw):
    if maxw is None or line_width(text, **kw) <= maxw:
        return [text]
    words, lines, cur = text.split(" "), [], ""
    for wd in words:
        t = wd if not cur else cur + " " + wd
        if line_width(t, **kw) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


@lru_cache(maxsize=2000)
def T(text, family="serif", size=40, color="#efe3c6", weight=400, italic=False, spacing=0.0,
      maxw=None, align="center", lh=None, shadows=(), glow=None, upper=False, colors=None) -> Box:
    """A text block (CSS-like): wraps at maxw, line height lh*size (default ~normal)."""
    if upper:
        text = text.upper()
    fill = hexc(color) if isinstance(color, str) else color
    kw = dict(family=family, size=size, weight=weight, italic=italic, spacing=spacing)
    lines = wrap(text, maxw, **kw)
    tiles = [text_tile(l, family, size, weight, italic, fill, spacing, None, shadows, glow,
                       colors if len(lines) == 1 else None) for l in lines]
    lhpx = (lh * size) if lh else tiles[0].h
    widths = [t.w for t in tiles]
    W = max(widths)
    H = lhpx * len(lines)
    pad = max(t.ox for t in tiles)
    img = Image.new("RGBA", (int(W + 2 * pad + 2), int(H + 2 * pad + 2)), (0, 0, 0, 0))
    for i, t in enumerate(tiles):
        x = pad + {"left": 0, "center": (W - t.w) / 2, "right": W - t.w}[align]
        y = pad + i * lhpx + (lhpx - t.h) / 2
        img.alpha_composite(t.img, (int(round(x - t.ox)), int(round(y - t.oy))))
    return Box(img, pad, pad, W, H)


def canvas_box(w, h, pad=40) -> tuple[Image.Image, ImageDraw.ImageDraw, int]:
    img = Image.new("RGBA", (int(w + 2 * pad), int(h + 2 * pad)), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img), pad


def draw_box(dst: Image.Image, b: Box, x: float, y: float) -> None:
    """Draw a box with its layout top-left at (x, y), applying its effects."""
    fx = b.fx
    op = fx.get("opacity", 1.0)
    if op <= 0.003:
        return
    x += fx.get("dx", 0.0)
    y += fx.get("dy", 0.0)
    img, ox, oy = b.img, b.ox, b.oy
    sc = fx.get("scale", 1.0)
    if abs(sc - 1) > 1e-3 and sc > 0.01:
        # scale around the layout box centre (CSS transform-origin: center)
        cx, cy = ox + b.w / 2, oy + b.h / 2
        img = scale_tile(img, sc)
        x += b.w / 2 - cx * sc
        y += b.h / 2 - cy * sc
        paste(dst, img, x, y, op, fx.get("blur", 0.0))
        return
    paste(dst, img, x - ox, y - oy, op, fx.get("blur", 0.0))


def col(items, gap=0.0, align="center", W=None) -> Box:
    """Stack boxes vertically; returns one Box (effects of children applied at compose time)."""
    items = [i for i in items if i is not None]
    w = max([b.w for b in items] + [W or 0])
    h = sum(b.h for b in items) + gap * max(0, len(items) - 1)
    pad = 120
    img = Image.new("RGBA", (int(w + 2 * pad), int(h + 2 * pad)), (0, 0, 0, 0))
    y = 0.0
    for b in items:
        x = {"center": (w - b.w) / 2, "left": 0, "right": w - b.w}[align]
        draw_box(img, b, pad + x, pad + y)
        y += b.h + gap
    return Box(img, pad, pad, w, h)


def row(items, gap=0.0, valign="center") -> Box:
    items = [i for i in items if i is not None]
    w = sum(b.w for b in items) + gap * max(0, len(items) - 1)
    h = max(b.h for b in items)
    pad = 120
    img = Image.new("RGBA", (int(w + 2 * pad), int(h + 2 * pad)), (0, 0, 0, 0))
    x = 0.0
    for b in items:
        y = {"center": (h - b.h) / 2, "top": 0, "bottom": h - b.h}[valign]
        draw_box(img, b, pad + x, pad + y)
        x += b.w + gap
    return Box(img, pad, pad, w, h)


def center_on(dst: Image.Image, b: Box, cx=960, cy=540) -> None:
    draw_box(dst, b, cx - b.w / 2, cy - b.h / 2)

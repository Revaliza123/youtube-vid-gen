"""Map pins, arrowheads and the small engraved icons (port of Icons.tsx and the pin/arrow bits of Map.tsx)."""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

from .core import PALETTE, _font_file, draw_path, font, hexc, radial_alpha, xform

PIN = "M0 0 C-4 -10 -13 -16 -13 -26 A13 13 0 1 1 13 -26 C13 -16 4 -10 0 0Z"
ARROW = "M0 0 L-20 -10 L-15 0 L-20 10Z"


def _a(c, op):
    return c[:3] + (int(c[3] * op) if len(c) > 3 else int(255 * op),)


def pin(d, x, y, Z, col, ink, inner):
    draw_path(d, PIN, x, y, Z, fill=col, stroke=ink, width=2 * Z)
    r = 4.5 * Z
    cx, cy = x, y - 26 * Z
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=inner)


def arrowhead(d, x, y, ang, Z, col, ink):
    draw_path(d, ARROW, x, y, Z, rot=ang, fill=col, stroke=ink, width=max(1, 1.2 * Z))


def _rrect(d, x, y, s, rx0, ry0, w, h, r, fill, stroke, sw):
    X0, Y0 = x + rx0 * s, y + ry0 * s
    d.rounded_rectangle([X0, Y0, X0 + w * s, Y0 + h * s], radius=max(0, r * s), fill=fill, outline=stroke,
                        width=max(1, int(round(sw * s))))


def draw_icon(d, name, x, y, size_px, frame=0, opacity=1.0, rot=0.0, color=None):
    if opacity <= 0.01 or size_px <= 1:
        return
    s = size_px / 48.0
    op = max(0.0, min(1.0, opacity))
    ink = hexc(color or PALETTE["ink"], op)
    fill = hexc("#e8d6ab", op)
    sw = 2.2

    def P(dstr, **kw):
        draw_path(d, dstr, x, y, s, rot=rot, **kw)

    if name == "tablet":
        P("M-12 -22 H12 Q17 -22 17 -17 V17 Q17 22 12 22 H-12 Q-17 22 -17 17 V-17 Q-17 -22 -12 -22Z",
          fill=hexc("#c79a64", op), stroke=ink, width=sw * s)
        for yy in (-12, -4, 4, 12):
            pts = xform([(-11, yy), (11, yy)], x, y, s, None, rot)
            from .core import dashed
            for seg in dashed(pts, 3 * s, 2.5 * s):
                d.line(seg, fill=ink, width=max(1, int(round(1.4 * s))))
    elif name == "seal":
        P("M-16 -19 H16 Q19 -19 19 -16 V16 Q19 19 16 19 H-16 Q-19 19 -19 16 V-16 Q-19 -19 -16 -19Z",
          fill=hexc("#d9c7a0", op), stroke=ink, width=sw * s)
        P("M-12 6 q4 -10 16 -8 q6 1 6 -5 M-10 6 v8 M8 4 v10 M-12 6 h20", stroke=ink, width=1.8 * s)
        P("M-12 -12 h4 M-4 -12 v-3 M2 -12 h5 M10 -14 v4", stroke=ink, width=1.6 * s)
    elif name == "envelope":
        P("M-20 -13 H20 V13 H-20Z", fill=fill, stroke=ink, width=sw * s)
        P("M-20 -13 L0 3 L20 -13", stroke=ink, width=sw * s)
        cx, cy = xform([(0, 3)], x, y, s, None, rot)[0]
        r = 4 * s
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=hexc(PALETTE["red"], op))
    elif name == "key":
        g = hexc(PALETTE["gold"], op)
        cx, cy = xform([(-10, 0)], x, y, s, None, rot)[0]
        r = 9 * s
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=g, width=max(1, int(round(4 * s))))
        P("M-1 0 H22 M14 0 v7 M19 0 v6", stroke=g, width=4 * s)
    elif name == "fire":
        fl = 1 + 0.12 * math.sin(frame * 0.9) + 0.06 * math.sin(frame * 2.3)
        for dd, fc, st in (
            ("M0 18 C-14 14 -14 -2 -4 -10 C-4 -2 0 -2 2 -6 C4 -14 0 -20 0 -22 C14 -14 16 4 6 14 C4 17 2 18 0 18Z",
             "#e2701f", "#7a2a0c"),
            ("M0 15 C-6 12 -6 4 -1 0 C0 5 3 5 4 2 C8 8 5 14 0 15Z", "#f7c84a", None),
        ):
            draw_path(d, dd, x, y, s / fl, rot=rot, sy=s * fl, fill=hexc(fc, op),
                      stroke=hexc(st, op) if st else None, width=1.6 * s)
    elif name == "question":
        r = 18 * s
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=ink, width=max(1, int(round(sw * s))))
        fnt = font(_font_file("serif", 600, False, "latin"), max(4, int(round(32 * s))))
        d.text((x, y + 11 * s), "?", font=fnt, fill=ink, anchor="ms")
    elif name == "boat":
        P("M-22 4 Q0 16 22 4 L16 10 Q0 18 -16 10Z", fill=hexc("#8a5a33", op), stroke=ink, width=sw * s)
        P("M0 -20 L14 -2 H0Z", fill=fill)
        P("M0 4 V-22 M0 -20 L14 -2 H0", stroke=ink, width=sw * s)
    elif name == "disc":
        r = 19 * s
        d.ellipse([x - r, y - r, x + r, y + r], fill=hexc("#c99962", op), outline=ink, width=max(1, int(round(sw * s))))
        pts = [(math.cos(i * 0.32) * (3 + i * 0.22), math.sin(i * 0.32) * (3 + i * 0.22)) for i in range(70)]
        d.line(xform(pts, x, y, s, None, rot), fill=ink, width=max(1, int(round(1.3 * s))), joint="curve")


def screen_glow(canvas: Image.Image, x, y, r, rgb, k):
    """Screen-blend a soft radial glow (alpha .95 -> .45 at 45% -> 0) onto an RGB canvas in place."""
    if k <= 0.005 or r < 1:
        return
    W, H = canvas.size
    x0, y0 = max(0, int(x - r)), max(0, int(y - r))
    x1, y1 = min(W, int(x + r) + 1), min(H, int(y + r) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    t = np.sqrt((xx - x) ** 2 + (yy - y) ** 2) / r
    a = np.interp(t, [0, 0.45, 1], [0.95, 0.45, 0.0]).astype(np.float32) * k
    reg = np.asarray(canvas.crop((x0, y0, x1, y1)), np.float32)
    c = np.array(rgb, np.float32)[None, None, :] * a[..., None]
    out = 255 - (255 - reg) * (255 - c) / 255
    canvas.paste(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), (x0, y0))

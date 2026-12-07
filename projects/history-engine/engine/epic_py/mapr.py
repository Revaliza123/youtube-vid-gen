"""MAP beats: parchment land on a rippled sea, Natural Earth geography, animated layers."""
from __future__ import annotations

import json
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

from . import icons
from .core import (INK, PALETTE, PUBLIC, clamp01, ease_in_out, ease_out, hash_str, hexc, lerp, load_image, place_text,
                   radial_alpha, ramp, rand, text_tile, dashed)

SS = 2  # supersampling for vector work


def merc_xy(lon, lat):
    lat = np.clip(lat, -85, 85)
    return np.radians(lon), np.log(np.tan(np.pi / 4 + np.radians(lat) / 2))


class Geo:
    def __init__(self):
        self.land = self._polys("land")
        self.land_hi = self._polys("land_hi")
        self.lakes = self._polys("lakes")
        self.rivers = self._lines("rivers")

    @staticmethod
    def _polys(name):
        fc = json.load(open(PUBLIC / "geo" / f"{name}.json"))
        polys = []
        for f in fc["features"]:
            g = f["geometry"]
            cs = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for poly in cs:
                rings = []
                for r in poly:
                    a = np.asarray(r, dtype=np.float64)
                    x, y = merc_xy(a[:, 0], a[:, 1])
                    rings.append(np.stack([x, y], 1))
                polys.append(rings)
        bbox = np.array([[r[0][:, 0].min(), r[0][:, 1].min(), r[0][:, 0].max(), r[0][:, 1].max()] for r in polys])
        return polys, bbox

    @staticmethod
    def _lines(name):
        fc = json.load(open(PUBLIC / "geo" / f"{name}.json"))
        lines = []
        for f in fc["features"]:
            g = f["geometry"]
            rank = (f.get("properties") or {}).get("scalerank", 10)
            cs = g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]
            for l in cs:
                a = np.asarray(l, dtype=np.float64)
                x, y = merc_xy(a[:, 0], a[:, 1])
                lines.append((rank if rank is not None else 10, np.stack([x, y], 1)))
        bbox = np.array([[l[:, 0].min(), l[:, 1].min(), l[:, 0].max(), l[:, 1].max()] for _, l in lines])
        return lines, bbox


_GEO: Geo | None = None


def geo() -> Geo:
    global _GEO
    if _GEO is None:
        _GEO = Geo()
    return _GEO


def cam_at(keys, t):
    if t <= keys[0]["t"]:
        k = keys[0]
        return k["center"], k["span"]
    for a, b in zip(keys, keys[1:]):
        if t <= b["t"]:
            k = ease_in_out(clamp01((t - a["t"]) / max(1e-6, b["t"] - a["t"])))
            c = [lerp(a["center"][0], b["center"][0], k), lerp(a["center"][1], b["center"][1], k)]
            return c, math.exp(lerp(math.log(a["span"]), math.log(b["span"]), k))
    k = keys[-1]
    return k["center"], k["span"]


class Proj:
    def __init__(self, center, span, W, H):
        self.k = W * 180 / (math.pi * span)
        self.cx, self.cy = merc_xy(np.array(center[0]), np.array(center[1]))
        self.cx, self.cy = float(self.cx), float(self.cy)
        self.W, self.H = W, H

    def pts(self, xy: np.ndarray) -> np.ndarray:
        out = np.empty_like(xy)
        out[:, 0] = self.W / 2 + (xy[:, 0] - self.cx) * self.k
        out[:, 1] = self.H / 2 - (xy[:, 1] - self.cy) * self.k
        return out

    def ll(self, lonlat):
        x, y = merc_xy(np.array(lonlat[0], dtype=float), np.array(lonlat[1], dtype=float))
        return self.W / 2 + (float(x) - self.cx) * self.k, self.H / 2 - (float(y) - self.cy) * self.k

    def view_bbox(self, margin):
        hw = (self.W / 2 + margin) / self.k
        hh = (self.H / 2 + margin) / self.k
        return self.cx - hw, self.cy - hh, self.cx + hw, self.cy + hh


def _visible(bbox, vb):
    return np.nonzero((bbox[:, 2] >= vb[0]) & (bbox[:, 0] <= vb[2]) & (bbox[:, 3] >= vb[1]) & (bbox[:, 1] <= vb[3]))[0]


def _ring_px(P: Proj, ring: np.ndarray, lim: float):
    p = P.pts(ring)
    np.clip(p[:, 0], -lim, P.W + lim, out=p[:, 0])
    np.clip(p[:, 1], -lim, P.H + lim, out=p[:, 1])
    q = np.round(p * 2) / 2
    keep = np.ones(len(q), bool)
    keep[1:] = np.any(np.abs(np.diff(q, axis=0)) >= 0.75, axis=1)
    q = q[keep]
    return [tuple(v) for v in q.tolist()]


def _box_blur(a: np.ndarray, r: int) -> np.ndarray:
    if r < 1:
        return a
    k = 2 * r + 1
    for axis in (0, 1):
        c = np.cumsum(np.pad(a, [(r + 1, r) if ax == axis else (0, 0) for ax in range(2)], mode="edge"), axis=axis, dtype=np.float32)
        if axis == 0:
            a = (c[k:] - c[:-k]) / k
        else:
            a = (c[:, k:] - c[:, :-k]) / k
    return a


# distance (in sigma units) from the coast for a blurred straight edge: v = 0.5 * erfc(d / (sqrt2))
_V = np.linspace(0.0005, 0.9995, 2000)


def _erfcinv_table():
    from math import erfc
    ds = np.linspace(-4, 4, 4001)
    vs = np.array([0.5 * erfc(d / math.sqrt(2)) for d in ds])
    return ds, vs


_DS, _VS = _erfcinv_table()

RIPPLES = [(44, "rgba(52,74,74,0.16)"), (40, "#93aaa3"), (30, "rgba(52,74,74,0.20)"), (26, "#97ada6"), (17, "rgba(52,74,74,0.26)"), (13, "#9db2aa")]


def _coast_shading(land_mask_small: Image.Image, S: float, W: int, H: int):
    """Ripple bands on the sea and a soft inner shade on land, from a blurred land mask."""
    a = np.asarray(land_mask_small, dtype=np.float32) / 255.0
    sw, sh = land_mask_small.size
    px_per_design = S * sw / W
    sigma = 9.0 * px_per_design
    r = max(1, int(round(math.sqrt(12 * sigma * sigma / 3 + 1) / 2)))
    b = _box_blur(_box_blur(_box_blur(a, r), r), r)
    b = np.clip(b, 0.0, 1.0)
    # signed distance from coast in design px (positive = sea)
    d = np.interp(b, _VS[::-1], _DS[::-1]) * sigma / px_per_design
    rgba = np.zeros((sh, sw, 4), np.float32)
    # bands are strokes centred on the coast: half widths outside the land
    base = np.zeros((sh, sw, 3), np.float32)
    alpha = np.zeros((sh, sw), np.float32)
    for w, col in RIPPLES:
        c = hexc(col)
        m = (d > 0) & (d <= w / 2)
        ca = c[3] / 255.0
        base[m] = base[m] * (1 - ca) + np.array(c[:3], np.float32) * ca
        alpha[m] = alpha[m] * (1 - ca) + ca
    # inner coastal shade, 5 px wide, rgba(120,85,45,0.22)
    inner = (d <= 0) & (d > -5)
    base[inner] = (120, 85, 45)
    alpha[inner] = 0.22 * np.clip(1 + d[inner] / 5 * 0.3, 0, 1)
    rgba[..., :3] = base
    rgba[..., 3] = alpha
    return rgba


class MapPainter:
    def __init__(self, W: int, H: int):
        self.W, self.H = W, H
        self.S = W / 1920
        Wss, Hss = W * SS, H * SS
        self.sea = np.asarray(load_image(str(PUBLIC / "epic/sea.jpg"), W, H), dtype=np.float32)
        self.parch = load_image(str(PUBLIC / "epic/parchment.jpg"), Wss, Hss)
        self.vig = radial_alpha(W, H, 0.5, 0.5, [(0, 0), (0.55, 0), (1.0, 0.35)])[..., None]
        self.vig_c = np.array([60, 35, 10], np.float32) / 255.0

    # ---- base geography -------------------------------------------------
    def base(self, P: Proj, Pss: Proj, span: float, rivers: float):
        G = geo()
        W, H, S = self.W, self.H, self.S
        Wss, Hss = W * SS, H * SS
        polys, bbox = G.land_hi if (span < 14) else G.land
        vb = Pss.view_bbox(120 * S * SS)
        vis = _visible(bbox, vb)
        rings_ss = []
        for i in vis:
            rings_ss.append([_ring_px(Pss, r, 300 * S * SS) for r in polys[i]])
        # small mask for coastal shading (quarter of the SS canvas)
        q = 4
        small = Image.new("L", (Wss // q, Hss // q), 0)
        sd = ImageDraw.Draw(small)
        for rings in rings_ss:
            for j, r in enumerate(rings):
                if len(r) > 2:
                    sd.polygon([(x / q, y / q) for x, y in r], fill=0 if j else 255)
        shade = _coast_shading(small, S, W, H)
        # sea + ripple bands at output size
        sh = np.asarray(Image.fromarray(np.uint8(np.clip(shade[..., :3], 0, 255))).resize((W, H), Image.BILINEAR), np.float32)
        sa = np.asarray(Image.fromarray(np.uint8(np.clip(shade[..., 3] * 255, 0, 255))).resize((W, H), Image.BILINEAR), np.float32)[..., None] / 255.0
        sea = self.sea * (1 - sa) + sh * sa
        canvas = Image.fromarray(sea.astype(np.uint8)).resize((Wss, Hss), Image.BILINEAR)
        # land fill
        mask = Image.new("L", (Wss, Hss), 0)
        md = ImageDraw.Draw(mask)
        for rings in rings_ss:
            for j, r in enumerate(rings):
                if len(r) > 2:
                    md.polygon(r, fill=0 if j else 255)
        canvas.paste(self.parch, (0, 0), mask)
        # inner shade on land (from the small field), multiplied by the land mask
        inner = Image.fromarray(np.uint8(np.clip(np.where(shade[..., 3] < 0.3, shade[..., 3], 0) * 255, 0, 255))).resize((Wss, Hss), Image.BILINEAR)
        from PIL import ImageChops
        inner = ImageChops.multiply(inner, mask)
        canvas.paste(Image.new("RGB", (Wss, Hss), (120, 85, 45)), (0, 0), inner)
        d = ImageDraw.Draw(canvas, "RGBA")
        lw = max(1, int(round(1.8 * S * SS)))
        ink = hexc(INK)
        for rings in rings_ss:
            for r in rings:
                if len(r) > 2:
                    d.line(r + [r[0]], fill=ink, width=lw)
        # lakes
        lp, lb = G.lakes
        for i in _visible(lb, vb):
            for j, r in enumerate(lp[i]):
                pts = _ring_px(Pss, r, 300 * S * SS)
                if len(pts) > 2:
                    d.polygon(pts, fill=(157, 178, 170) if j == 0 else None)
                    d.line(pts + [pts[0]], fill=ink, width=max(1, int(round(S * SS))))
        # rivers
        if rivers > 0:
            rank = 9 if span < 12 else 6 if span < 30 else 4
            ln, lbx = G.rivers
            col = hexc("#5f8399", 0.8 * rivers)
            rw = max(1, int(round(1.6 * S * SS)))
            for i in _visible(lbx, vb):
                rk, l = ln[i]
                if rk <= rank:
                    pts = _ring_px(Pss, l, 300 * S * SS)
                    if len(pts) > 1:
                        d.line(pts, fill=col, width=rw, joint="curve")
        return canvas, mask

    def finish(self, canvas_ss: Image.Image) -> Image.Image:
        W, H, S = self.W, self.H, self.S
        img = canvas_ss.resize((W, H), Image.BOX)
        d = ImageDraw.Draw(img, "RGBA")
        ink = hexc(INK)
        d.rectangle([22 * S, 22 * S, W - 22 * S, H - 22 * S], outline=ink[:3] + (191,), width=max(1, int(round(2 * S))))
        d.rectangle([30 * S, 30 * S, W - 30 * S, H - 30 * S], outline=ink[:3] + (153,), width=1)
        a = np.asarray(img, np.float32) / 255.0
        a = a * (1 - self.vig + self.vig * self.vig_c)
        return Image.fromarray(np.uint8(np.clip(a * 255, 0, 255)))


_PAINTERS: dict = {}


def painter(W, H) -> MapPainter:
    if (W, H) not in _PAINTERS:
        _PAINTERS[(W, H)] = MapPainter(W, H)
    return _PAINTERS[(W, H)]


# ---- layers ------------------------------------------------------------------

LABEL_STROKE = (241, 226, 189, 217)


def label(img, x, y, text, o, S, size=None, color=None, style="site", glow=0.0):
    if o <= 0.001:
        return
    is_region, is_sea = style == "region", style == "sea"
    fs = size if size is not None else (40 if is_region else 30)
    fill = hexc(PALETTE["gold"]) if style == "gold" else hexc(color) if color else hexc("#3d5a5a") if is_sea else hexc(INK)
    spacing = (0.32 if is_region else 0.22 if is_sea else 0.04) + (1 - o) * 0.25
    spacing = round(spacing * 40) / 40
    fam = "display" if (is_region or is_sea) else "serif"
    tt = text_tile(text, fam, fs * S, 600 if is_region else 500, is_sea, fill, spacing,
                   None if is_sea else (3 * S, LABEL_STROKE),
                   (), (8 * S + glow * 10 * S, (243, 213, 138, int(230 * glow))) if glow > 0.05 else None)
    blur = (1 - o) * 3 * S if (glow <= 0 and o < 1) else 0
    place_text(img, tt, x, y, "ms", o * (0.8 if is_sea else 1), blur)


def sample_path(pts, curve):
    out = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1
        cx = mx + (-dy / L) * curve * L
        cy = my + (dx / L) * curve * L
        n = 48
        for j in range(0 if i == 0 else 1, n + 1):
            t = j / n
            a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
            out.append((a * x0 + b * cx + c * x1, a * y0 + b * cy + c * y1))
    cum = [0.0]
    for i in range(1, len(out)):
        cum.append(cum[-1] + math.hypot(out[i][0] - out[i - 1][0], out[i][1] - out[i - 1][1]))
    return out, cum


def partial(s, prog):
    p, cum = s
    total = cum[-1] or 1
    target = total * clamp01(prog)
    pts = [p[0]]
    i = 1
    while i < len(p) and cum[i] <= target:
        pts.append(p[i])
        i += 1
    if i < len(p):
        seg = (cum[i] - cum[i - 1]) or 1
        k = (target - cum[i - 1]) / seg
        pts.append((lerp(p[i - 1][0], p[i][0], k), lerp(p[i - 1][1], p[i][1], k)))
    tip = pts[-1]
    prev = pts[-2] if len(pts) > 1 else tip
    ang = math.degrees(math.atan2(tip[1] - prev[1], tip[0] - prev[0]))
    return pts, tip, ang


def _thick(d, pts, col, w, dash=None):
    w = max(1, int(round(w)))
    segs = dashed(pts, *dash) if dash else [pts]
    r = w / 2
    for s in segs:
        if len(s) > 1:
            d.line(s, fill=col, width=w, joint="curve")
            for q in (s[0], s[-1]):
                d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col)


def render_map(spec, f: float, dur: float, W: int, H: int) -> Image.Image:
    S = W / 1920
    mp = painter(W, H)
    t = clamp01(f / max(1, dur - 1))
    center, span = cam_at(spec["camera"], t)
    Pss = Proj(center, span, W * SS, H * SS)
    canvas, landmask = mp.base(None, Pss, span, spec.get("rivers", 1))
    d = ImageDraw.Draw(canvas, "RGBA")
    Z = S * SS  # design px -> canvas px
    F = lambda x, dflt=0.0: (dflt if x is None else x) * dur  # noqa: E731
    P = Pss.ll
    texts = []  # labels drawn after vectors (kept in layer order relative to each other)

    def flush_texts():
        for args in texts:
            label(canvas, *args)
        texts.clear()

    for i, L in enumerate(spec["layers"]):
        ty = L["type"]
        if ty == "label":
            o = ramp(f, F(L.get("t")), F(L.get("t")) + 14, ease_out)
            x, y = P(L["at"])
            g = o * (0.6 + 0.4 * math.sin(f / 7)) if L.get("style") == "gold" else 0
            texts.append((x + L.get("dx", 0) * Z, y + L.get("dy", 0) * Z, L["text"], o, Z, L.get("size"), L.get("color"), L.get("style", "site"), g))
        elif ty == "pin":
            t0 = F(L.get("t"))
            k = ramp(f, t0, t0 + 12, ease_out)
            fk = 1 - ramp(f, F(L["fade"]), F(L["fade"]) + 10) if L.get("fade") is not None else 1
            if k <= 0:
                continue
            x, y = P(L["at"])
            op = k * fk
            drop = (1 - k) * -40 * Z
            col = hexc(L.get("color") or PALETTE["red"], op)
            d.ellipse([x - 9 * k * Z, y + 2 * Z - 3.5 * k * Z, x + 9 * k * Z, y + 2 * Z + 3.5 * k * Z], fill=(40, 25, 10, int(89 * op)))
            icons.pin(d, x, y + drop, Z, col, hexc(INK, op), (241, 226, 189, int(255 * op)))
            if L.get("text"):
                flush_texts()
                label(canvas, x + L.get("dx", 0) * Z, y - 50 * Z + L.get("dy", 0) * Z, L["text"], ramp(f, t0 + 6, t0 + 22, ease_out) * fk, Z)
        elif ty == "dots":
            t0 = F(L.get("t"))
            stag = L.get("stagger", 0.06) * dur
            grey_at = F(L["grey"]) if L.get("grey") is not None else None
            for j, p in enumerate(L["points"]):
                s = t0 + j * stag
                k = ramp(f, s, s + 9, ease_out)
                if k <= 0:
                    continue
                x, y = P(p["at"])
                if L.get("slideTo") and j % 2 == 0:
                    sa = F(L.get("slideAt"), 0.5)
                    sk = ramp(f, sa, sa + dur * 0.3)
                    tx, ty2 = P(L["slideTo"])
                    x, y = lerp(x, tx, sk), lerp(y, ty2, sk)
                g = ramp(f, grey_at + j * stag, grey_at + j * stag + 12) if grey_at is not None else 0
                col = hexc(L.get("color") or PALETTE["amber"])
                pop = 1 + 0.5 * math.sin(math.pi * clamp01((f - s) / 9))
                r1 = 14 * k * (1 - g) * Z
                if r1 > 0.5:
                    d.ellipse([x - r1, y - r1, x + r1, y + r1], fill=col[:3] + (int(64 * (1 - g)),))
                fc = (int(lerp(217, 120, g)), int(lerp(138, 112, g)), int(lerp(43, 100, g)), 255) if g > 0 else col
                r2 = 7 * k * pop * Z
                d.ellipse([x - r2, y - r2, x + r2, y + r2], fill=fc, outline=hexc(INK), width=max(1, int(round(1.6 * Z))))
                if p.get("text") and L.get("labels", True) is not False:
                    texts.append((x + p.get("dx", 0) * Z, y - 18 * Z + p.get("dy", 0) * Z, p["text"], k * (1 - 0.5 * g), Z, 26))
        elif ty == "route":
            t0 = F(L.get("t"))
            t1 = F(L.get("t1"), (L.get("t") or 0) + 0.45)
            prog = ramp(f, t0, t1)
            if prog <= 0:
                continue
            fade = 1 - ramp(f, F(L["fadeAt"]), F(L["fadeAt"]) + 14) if L.get("fadeAt") is not None else 1
            s = sample_path([P(q) for q in L["path"]], L.get("curve", 0.18))
            pts, tip, ang = partial(s, prog)
            col = hexc(L.get("color") or PALETTE["red"], fade)
            w = L.get("width", 4)
            dash = (14 * Z, 10 * Z) if L.get("dashed") else None
            _thick(d, pts, (241, 226, 189, int(179 * fade)), (w + 4) * Z, dash)
            _thick(d, pts, col, w * Z, dash)
            if L.get("arrow", True) is not False and prog > 0.02 and not L.get("traveller"):
                icons.arrowhead(d, tip[0], tip[1], ang, Z, col, hexc(INK, fade))
            if L.get("traveller"):
                to = 1 if prog < 1 else 1 - ramp(f, t1, t1 + 10)
                icons.draw_icon(d, L["traveller"], tip[0], tip[1], 42 * Z, f, to * fade)
            if L.get("label"):
                mid = partial(s, 0.5)[1]
                texts.append((mid[0], mid[1] - 22 * Z, L["label"], ramp(f, t0 + (t1 - t0) * 0.5, t1) * fade, Z, 30, L.get("color") or PALETTE["red"]))
            if L.get("endText"):
                eo = ramp(f, t1, t1 + 10) * fade
                if eo > 0:
                    icons.draw_icon(d, "question", tip[0] + 26 * Z, tip[1] - 8 * Z, 40 * Z, f, eo)
        elif ty == "territory":
            t0 = F(L.get("t"))
            t1 = F(L.get("t1"), (L.get("t") or 0) + 0.4)
            k = ramp(f, t0, t1, ease_out)
            if k <= 0:
                continue
            flush_texts()
            pts = [P(q) for q in L["polygon"]]
            cx = sum(q[0] for q in pts) / len(pts)
            cy = sum(q[1] for q in pts) / len(pts)
            c = P(L["growFrom"]) if L.get("growFrom") else (cx, cy)
            r = k * max(W, H) * SS * 1.2
            m = Image.new("L", canvas.size, 0)
            ImageDraw.Draw(m).ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=255)
            if L.get("clipLand", True) is not False:
                from PIL import ImageChops
                m = ImageChops.multiply(m, landmask)
            col = hexc(L.get("color") or PALETTE["green"])
            poly = Image.new("L", canvas.size, 0)
            pd = ImageDraw.Draw(poly)
            pd.polygon(pts, fill=int(255 * L.get("opacity", 0.42)))
            # dotted outline (dash 2 7, round caps width 4)
            outline = Image.new("L", canvas.size, 0)
            od = ImageDraw.Draw(outline)
            for seg in dashed(pts + [pts[0]], 2 * Z, 7 * Z):
                q = seg[0]
                rr = 2.6 * Z
                od.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=230)
            from PIL import ImageChops
            a = ImageChops.lighter(poly, outline)
            a = ImageChops.multiply(a, m)
            canvas.paste(Image.new("RGB", canvas.size, col[:3]), (0, 0), a)
            d = ImageDraw.Draw(canvas, "RGBA")
            if L.get("label"):
                texts.append((cx, cy, L["label"], ramp(f, t1 - 6, t1 + 10, ease_out), Z, 34, "#2f4a26", "region"))
        elif ty == "glow":
            t0 = F(L.get("t"))
            k = ramp(f, t0, t0 + 18, ease_out)
            if k <= 0:
                continue
            flush_texts()
            x, y = P(L["at"])
            pulse = 0.85 + 0.15 * math.sin(f / 6) if L.get("pulse") else 1
            flick = 0.6 + 0.4 * rand(math.floor(f / 3) + i) if L.get("flicker") else 1
            dim = 1 - 0.75 * ramp(f, F(L["dim"]), F(L["dim"]) + 20) if L.get("dim") is not None else 1
            r = L.get("radius", 90) * pulse * Z
            icons.screen_glow(canvas, x, y, r, hexc(L.get("color") or PALETTE["amber"])[:3], k * flick * dim)
            d = ImageDraw.Draw(canvas, "RGBA")
        elif ty == "icon":
            t0 = F(L.get("t"))
            n = L.get("stack", 1)
            x, y = P(L["at"])
            for j in range(n):
                s = t0 + j * 5
                k = ramp(f, s, s + 10, ease_out)
                if k <= 0:
                    continue
                spin = math.sin(ramp(f, t0, t0 + dur * 0.35) * math.pi) * 180 if L.get("spin") else 0
                ddx = (rand(j + 3) - 0.5) * 14 * Z if n > 1 else 0
                rot = spin + ((rand(j) - 0.5) * 20 if n > 1 else 0)
                icons.draw_icon(d, L["icon"], x + ddx, y - j * 9 * Z - (1 - k) * 30 * Z, L.get("size", 52) * Z, f, k, rot)
        elif ty == "fires":
            t0 = F(L.get("t"))
            stag = L.get("stagger", 0.08) * dur
            for j, p in enumerate(L["points"]):
                s = t0 + j * stag
                k = ramp(f, s, s + 8, ease_out)
                if k <= 0:
                    continue
                x, y = P(p)
                y -= 10 * Z
                rr = 34 * k * Z
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(230, 110, 30, 71))
                icons.draw_icon(d, "fire", x, y, 46 * Z * k, f + j * 7, 1)
        elif ty == "darken":
            k = ramp(f, F(L.get("t")), F(L.get("t1"), (L.get("t") or 0) + 0.35))
            if k <= 0:
                continue
            flush_texts()
            amt = k * L.get("amount", 0.72)
            a = np.full((canvas.size[1], canvas.size[0]), amt, np.float32)
            if L.get("keep"):
                kx, ky = P(L["keep"])
                R = L.get("keepRadius", 140) * Z
                x0, y0, x1, y1 = int(max(0, kx - R)), int(max(0, ky - R)), int(min(canvas.size[0], kx + R)), int(min(canvas.size[1], ky + R))
                if x1 > x0 and y1 > y0:
                    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
                    dd = np.sqrt((xx - kx) ** 2 + (yy - ky) ** 2) / R
                    a[y0:y1, x0:x1] *= np.interp(dd, [0, 0.55, 1], [0, 0, 1]).astype(np.float32)
            base = np.asarray(canvas, np.float32)
            base = base * (1 - a[..., None]) + np.array([13, 9, 5], np.float32) * a[..., None]
            canvas = Image.fromarray(base.astype(np.uint8))
            d = ImageDraw.Draw(canvas, "RGBA")
    flush_texts()
    return mp.finish(canvas)

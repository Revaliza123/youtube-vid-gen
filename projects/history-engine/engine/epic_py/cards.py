"""CARD beats (port of Cards.tsx), laid out at 1920x1080."""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .core import (PALETTE, PUBLIC, clamp01, dashed, draw_path, ease_out, ease_out_expo, hexc, interp, lerp, load_image,
                   paste, radial_alpha, ramp, svg_path, text_tile, xform)
from .layout import Box, T, center_on, col, draw_box, row, spacer

GOLD, CREAM, NIGHT = PALETTE["gold"], PALETTE["cream"], PALETTE["night"]
DW, DH = 1920, 1080


def reveal(f, at, ln=14):
    k = ramp(f, at, at + ln, ease_out)
    return dict(opacity=k, dy=(1 - k) * 18, blur=(1 - k) * 6 if k < 1 else 0.0)


@lru_cache(maxsize=2)
def _paper():
    return load_image(str(PUBLIC / "epic/dark_paper.jpg"), DW, DH)


CORNER = "M0 40 Q0 0 40 0 M12 52 Q12 12 52 12"


def frame_bg(k) -> Image.Image:
    img = _paper().copy()
    d = ImageDraw.Draw(img, "RGBA")
    W, H = DW, DH
    rect = [(80, 80), (W - 80, 80), (W - 80, H - 80), (80, H - 80), (80, 80)]
    c = 2 * (W - 160 + H - 160)
    if k > 0:
        L = c * k
        pts, acc = [rect[0]], 0.0
        for a, b in zip(rect, rect[1:]):
            seg = math.dist(a, b)
            if acc + seg >= L:
                t = (L - acc) / seg
                pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
                break
            pts.append(b)
            acc += seg
        d.line(pts, fill=hexc(GOLD, 0.75), width=2)
        d.rectangle([92, 92, W - 92, H - 92], outline=hexc(GOLD, 0.5 * k), width=1)
        for x, y, sx, sy in ((80, 80, 1, 1), (W - 80, 80, -1, 1), (80, H - 80, 1, -1), (W - 80, H - 80, -1, -1)):
            for P, closed in svg_path(CORNER):
                Q = [(x + px * sx, y + py * sy) for px, py in P]
                d.line(Q, fill=hexc(GOLD, k), width=2, joint="curve")
            cx, cy = x + 22 * sx, y + 22 * sy
            d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=hexc(GOLD, k))
    return img


def rule(k, w=520) -> Box:
    img = Image.new("RGBA", (w + 40, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ox, oy = 20, 20
    if k > 0:
        d.line([(ox + w / 2 - w / 2 * k, oy + 12), (ox + w / 2 + w / 2 * k, oy + 12)], fill=hexc(GOLD), width=2)
        d.polygon([(ox + w / 2, oy + 4), (ox + w / 2 + 8, oy + 12), (ox + w / 2, oy + 20), (ox + w / 2 - 8, oy + 12)], fill=hexc(GOLD, k))
    return Box(img, ox, oy, w, 24)


def fmt(v, dec=0):
    return f"{v:,.{dec}f}"


def _shadow(s):
    return tuple((0, 0, b, hexc(c)) for b, c in s)


def card(spec, f, dur, W, H, base_dir, bid) -> Image.Image:
    kind = spec["kind"]
    fk = ramp(f, 0, 24, ease_out)
    if kind not in ("grid", "endscreen"):
        img = frame_bg(fk)
    if kind == "title":
        sc = interp(f, [0, dur], [1, 1.05])
        b = col([
            T(spec["title"], "display", 92, GOLD, weight=600, maxw=1500, lh=1.12, spacing=0.04,
              glow=(30, hexc("rgba(217,178,95,0.35)"))).with_fx(**reveal(f, 6, 22)),
            rule(ramp(f, 18, 40, ease_out), 700),
            T(spec["subtitle"], "serif", 40, CREAM, italic=True).with_fx(**reveal(f, 30)) if spec.get("subtitle") else None,
        ], gap=26).with_fx(scale=sc)
        center_on(img, b)
    elif kind == "chapter":
        b = col([
            T(spec["numeral"], "display", 120, GOLD, spacing=0.1).with_fx(**reveal(f, 4, 18)),
            rule(ramp(f, 12, 32, ease_out)),
            T(spec["title"], "serif", 76, CREAM, maxw=1500).with_fx(**reveal(f, 16, 18)),
        ], gap=18)
        center_on(img, b)
    elif kind == "quote":
        lines = spec.get("lines", [])
        tr = spec.get("translation") or []
        n = len(lines) + len(tr)
        step = max(10, dur * 0.6 / max(1, n))
        insc = spec.get("style") == "inscription"
        items = []
        for i, l in enumerate(lines):
            items.append(T(l, "serif", 56 if insc else 58, GOLD if insc else CREAM, italic=not insc, maxw=1480,
                           lh=1.25, spacing=0.06 if insc else 0.0).with_fx(**reveal(f, 8 + i * step, 18)))
        for i, l in enumerate(tr):
            items.append(T(l, "serif", 50, CREAM, italic=True, maxw=1480).with_fx(**reveal(f, 8 + (len(lines) + i) * step, 18)))
        items += [spacer(0, 18), rule(ramp(f, 8 + n * step, 8 + n * step + 16, ease_out), 360),
                  T(spec.get("attribution", ""), "serif", 32, GOLD, spacing=0.08, maxw=1480).with_fx(**reveal(f, 12 + n * step, 18))]
        body = col(items, gap=16, W=1480)
        q = T("“", "serif", 150, GOLD, lh=0.6).with_fx(opacity=0.35 * fk)
        tot = q.h + 16 + body.h
        y0 = DH / 2 - tot / 2
        draw_box(img, q, 220, y0)
        draw_box(img, body, DW / 2 - body.w / 2, y0 + q.h + 16)
    elif kind == "number":
        k = ramp(f, 6, dur * 0.65, ease_out_expo)
        back = spec.get("backdrop", "none")
        if back != "none":
            pull = interp(f, [0, dur], [1.25, 1])
            lay = Image.new("RGBA", (DW, DH), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            cw = 120 if back == "cards" else 80
            per_row = int((DW - 120 + 10) // (cw + 10))
            rows_ = math.ceil(160 / per_row)
            gh = rows_ * 80 + (rows_ - 1) * 10
            y0 = (DH - gh) / 2
            for i in range(160):
                r_, c_ = divmod(i, per_row)
                nrow = min(per_row, 160 - r_ * per_row)
                rw = nrow * cw + (nrow - 1) * 10
                x = (DW - rw) / 2 + c_ * (cw + 10)
                y = y0 + r_ * 90
                o = ramp(f, (i % 40) * 0.6, (i % 40) * 0.6 + 8)
                if o <= 0:
                    continue
                fillc = hexc("#d8c69c" if back == "cards" else "#bfb39a", o)
                d.rounded_rectangle([x, y, x + cw, y + 80], radius=3 if back == "cards" else 8, fill=fillc)
                if back == "cards":
                    for j, a in enumerate((0.5, 0.35, 0.35)):
                        yy = y + 14 + j * 14
                        d.rectangle([x + 10, yy, x + cw - 10, yy + 3], fill=(80, 50, 20, int(255 * a * o)))
            if abs(pull - 1) > 1e-3:
                lay = lay.resize((int(DW * pull), int(DH * pull)), Image.BILINEAR)
                l, t = (lay.width - DW) // 2, (lay.height - DH) // 2
                lay = lay.crop((l, t, l + DW, t + DH))
            paste(img, lay, 0, 0, 0.32)
        val = (spec.get("prefix") or "") + fmt(spec["value"] * k, spec.get("decimals", 0)) + (spec.get("suffix") or "")
        b = col([
            T(val, "display", 190, GOLD, shadows=((0, 0, 40, hexc("rgba(0,0,0,0.9)")),), glow=(30, hexc("rgba(217,178,95,0.35)"))),
            T(spec.get("label", ""), "serif", 54, CREAM, shadows=((0, 2, 10, hexc("#000")),)).with_fx(**reveal(f, 20)),
        ], gap=14)
        center_on(img, b)
    elif kind == "text":
        st = ramp(f, dur * 0.3, dur * 0.3 + 6) if spec.get("stamp") else 0
        shake = math.sin(f * 3) * 4 if spec.get("stamp") and dur * 0.3 + 6 < f < dur * 0.3 + 14 else 0
        b = col([
            T(spec["text"], "serif", 96, CREAM, maxw=1500).with_fx(**reveal(f, 6, 20)),
            T(spec["sub"], "serif", 40, GOLD, italic=True).with_fx(**reveal(f, 18)) if spec.get("sub") else None,
        ], gap=24)
        center_on(img, b, 960 + shake, 540 + shake / 2)
        if st > 0:
            t = T(spec["stamp"], "display", 110, PALETTE["red"], weight=600, spacing=0.12)
            bw, bh = t.w + 80 + 16, t.h + 12 + 16
            st_img = Image.new("RGBA", (int(bw) + 20, int(bh) + 20), (0, 0, 0, 0))
            sd = ImageDraw.Draw(st_img)
            sd.rectangle([10, 10, 10 + bw, 10 + bh], outline=hexc(PALETTE["red"]), width=8)
            draw_box(st_img, t, 10 + 8 + 40, 10 + 8 + 6)
            sc = 2.2 - 1.2 * st
            st_img = st_img.rotate(12, resample=Image.BICUBIC, expand=True)
            st_img = st_img.resize((max(1, int(st_img.width * sc)), max(1, int(st_img.height * sc))), Image.BILINEAR)
            # screen blend
            cy = 540 + 220 / 2
            x0, y0 = int(960 - st_img.width / 2), int(cy - st_img.height / 2)
            a = np.asarray(st_img, np.float32)
            al = a[..., 3:4] / 255 * st
            x1, y1 = max(0, x0), max(0, y0)
            x2, y2 = min(DW, x0 + st_img.width), min(DH, y0 + st_img.height)
            if x2 > x1 and y2 > y1:
                reg = np.asarray(img.crop((x1, y1, x2, y2)), np.float32)
                src = a[y1 - y0:y2 - y0, x1 - x0:x2 - x0, :3]
                al = al[y1 - y0:y2 - y0, x1 - x0:x2 - x0]
                scr = 255 - (255 - reg) * (255 - src) / 255
                out = reg * (1 - al) + scr * al
                img.paste(Image.fromarray(out.astype(np.uint8)), (x1, y1))
    elif kind == "table":
        cols_ = spec["columns"]
        rows_ = spec["rows"]
        step = dur * 0.6 / max(1, len(rows_))
        colw = [420] + [300] * len(cols_)
        gw = sum(colw) + 10 * len(cols_)
        heads = [T(c, "display", 40, GOLD) for c in cols_]
        hh = max(h.h for h in heads) + 12 + 1.5
        lab = [T(r["label"], "serif", 42, CREAM, italic=True, maxw=410) for r in rows_]
        cells = [[T(v, "serif", 72 if len(v) <= 2 else 40, "#8fbf6a" if v == "✓" else "#d0533f" if v == "✗" else CREAM) for v in r["cells"]] for r in rows_]
        rh = [max([lab[i].h] + [c.h for c in cells[i]]) for i in range(len(rows_))]
        gh = hh + sum(rh) + 30 * len(rows_)
        x0, y0 = (DW - gw) / 2, (DH - gh) / 2
        d = ImageDraw.Draw(img, "RGBA")
        x = x0 + colw[0] + 10
        for i, h in enumerate(heads):
            fx = reveal(f, 4 + i * 4)
            draw_box(img, h.with_fx(**fx), x + 150 - h.w / 2, y0 + (hh - 13.5 - h.h) / 2)
            if fx["opacity"] > 0:
                d.line([(x, y0 + hh + fx["dy"]), (x + 300, y0 + hh + fx["dy"])], fill=hexc(GOLD, fx["opacity"]), width=2)
            x += 310
        y = y0 + hh + 30
        for ri in range(len(rows_)):
            draw_box(img, lab[ri].with_fx(**reveal(f, 12 + ri * step)), x0, y + (rh[ri] - lab[ri].h) / 2)
            x = x0 + colw[0] + 10
            for ci, c in enumerate(cells[ri]):
                k = ramp(f, 16 + ri * step + ci * 5, 26 + ri * step + ci * 5, ease_out)
                draw_box(img, c.with_fx(opacity=k, scale=0.6 + 0.4 * k), x + 150 - c.w / 2, y + (rh[ri] - c.h) / 2)
                x += 310
            y += rh[ri] + 30
    elif kind == "signgroups":
        fam = "lina" if spec.get("script") == "lina" else "linb"
        step = dur * 0.5 / max(1, len(spec["groups"]))
        groups = []
        for gi, g in enumerate(spec["groups"]):
            glyphs = list(g["glyphs"])
            syl = g["translit"].split("-")
            cells = []
            for i, ch in enumerate(glyphs):
                hf = g.get("highlightFrom")
                hi = ramp(f, 20 + gi * step, 32 + gi * step) if hf is not None and i >= hf else 0
                c1 = (int(217 + 30 * hi), int(178 - 40 * hi), int(95 - 50 * hi), 255) if hi > 0 else hexc(CREAM)
                gl = (24 * hi, (217, 138, 43, int(255 * hi))) if hi > 0.02 else None
                cells.append(col([T(ch, fam, 96, c1, glow=gl),
                                  T(syl[i] if i < len(syl) else "", "serif", 34, PALETTE["amber"] if hi > 0 else "rgba(239,227,198,0.7)", spacing=0.05)],
                                 W=120))
            groups.append(row(cells, gap=26, valign="bottom").with_fx(**reveal(f, 6 + gi * 6)))
        if spec.get("caption"):
            groups.append(T(spec["caption"], "serif", 36, GOLD, italic=True).with_fx(**reveal(f, dur * 0.55)))
        center_on(img, col(groups, gap=46))
    elif kind == "signpairs":
        step = dur * 0.6 / max(1, len(spec["pairs"]))
        d = ImageDraw.Draw(img, "RGBA")
        hl, hr = T(spec.get("leftLabel", ""), "display", 38, GOLD), T(spec.get("rightLabel", ""), "display", 38, GOLD)
        rows_ = []
        for p in spec["pairs"]:
            rows_.append((T(p["a"], "lina", 92, CREAM), T(p["b"], "linb", 92, CREAM), T(p["value"], "serif", 34, GOLD)))
        rh = max(max(a.h, b.h, 60) for a, b, _ in rows_)
        tot = hl.h + 20 + 10 + len(rows_) * (rh + 10) - 10
        y = (DH - tot) / 2
        x0 = (DW - 1100) / 2
        draw_box(img, hl, x0, y)
        draw_box(img, hr, x0 + 1100 - hr.w, y)
        y += hl.h + 20 + 10
        for i, (a, b, v) in enumerate(rows_):
            o = ramp(f, 4 + i * step, 10 + i * step)
            k = ramp(f, 8 + i * step, 8 + i * step + 14, ease_out)
            if o > 0:
                draw_box(img, a.with_fx(opacity=o), x0 + 70 - a.w / 2, y + (rh - a.h) / 2)
                draw_box(img, b.with_fx(opacity=o), x0 + 1100 - 70 - b.w / 2, y + (rh - b.h) / 2)
                sx = x0 + 140 + (1100 - 280 - 640) / 2
                sy = y + (rh - 60) / 2
                if k > 0:
                    for seg in dashed([(sx + 10, sy + 30), (sx + 10 + 620 * k, sy + 30)], 6, 6):
                        d.line(seg, fill=hexc(GOLD, o), width=2)
                    tt = text_tile(spec["pairs"][i]["value"], "serif", 34, 400, False, hexc(GOLD))
                    paste(img, tt.img, sx + 320 - tt.w / 2 - tt.ox, sy + 22 - tt.asc - tt.oy, k * o)
            y += rh + 10
    elif kind == "grid":
        img = grid(spec, f, dur)
    elif kind == "options":
        opts = spec["options"]
        items = []
        if spec.get("glyphs"):
            items.append(T(spec["glyphs"], "serif", 40, GOLD, spacing=0.3).with_fx(**reveal(f, 4)))
        if spec.get("title"):
            items.append(T(spec["title"], "serif", 52, CREAM).with_fx(**reveal(f, 4)))
        ob = []
        for i, o in enumerate(opts):
            k = ramp(f, dur * 0.15 + i * dur * 0.12, dur * 0.15 + i * dur * 0.12 + 14) * (1 - ramp(f, dur * 0.78, dur * 0.95))
            ob.append(T(o, "serif", 80, CREAM, italic=True).with_fx(opacity=0.75 * k, dy=(1 - k) * 20))
        items.append(row(ob, gap=120))
        items.append(T("WE DO NOT KNOW" if opts else " ", "serif", 34, GOLD, spacing=0.25)
                     .with_fx(opacity=ramp(f, dur * 0.55, dur * 0.7) * (1 - ramp(f, dur * 0.85, dur))))
        center_on(img, col(items, gap=60))
    elif kind == "bars":
        g = spec["glyphs"]
        n = len(g)
        lay = Image.new("RGBA", (n * 220 + 200, 720), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        OX, OY = 100, 100
        for i, gl in enumerate(g):
            k = ramp(f, 6 + i * 8, 20 + i * 8, ease_out)
            v = spec["values"][i] if i < len(spec["values"]) else 0.5
            bh = 260 * clamp01(v + 0.12 * math.sin(f / 9 + i)) * k
            x = i * 220 + 110
            if bh > 0:
                d.rectangle([OX + x - 40, OY + 300 - bh, OX + x + 40, OY + 300], fill=hexc(PALETTE["amber"], 0.75))
            tt = text_tile(gl, "serif", 92, 400, False, hexc(CREAM))
            paste(lay, tt.img, OX + x - tt.w / 2 - tt.ox, OY + 440 - tt.asc - tt.oy, ramp(f, i * 4, i * 4 + 10))
            if i < n - 1:
                a = ramp(f, 14 + i * 8, 26 + i * 8)
                if a > 0:
                    xe = OX + x + 60 + 100 * a
                    d.line([(OX + x + 60, OY + 410), (xe, OY + 410)], fill=hexc(GOLD), width=3)
                    d.polygon([(xe + 4, OY + 410), (xe - 14, OY + 401), (xe - 14, OY + 419)], fill=hexc(GOLD))
        items = [Box(lay, OX, OY, n * 220, 520)]
        if spec.get("caption"):
            items.append(T(spec["caption"], "serif", 38, GOLD, italic=True).with_fx(**reveal(f, dur * 0.4)))
        center_on(img, col(items, gap=30))
    elif kind == "scale":
        L = 1300
        lay = Image.new("RGBA", (L + 300 + 200, 560), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay, "RGBA")
        OX, OY = 100 + 150, 100 + 200
        if spec.get("band"):
            b0, b1 = spec["band"]
            d.rectangle([OX + b0 * L, OY - 40, OX + b1 * L, OY + 40], fill=hexc(PALETTE["green"], 0.3 * ramp(f, 10, 30)))
        d.line([(OX, OY), (OX + L * ramp(f, 2, 20, ease_out), OY)], fill=hexc(CREAM), width=3)
        for txt, x in ((spec.get("left", ""), 0), (spec.get("right", ""), L)):
            tt = text_tile(txt, "serif", 40, 400, False, hexc(CREAM))
            paste(lay, tt.img, OX + x - tt.w / 2 - tt.ox, OY + 80 - tt.asc - tt.oy, ramp(f, 8, 18))
        for i, m in enumerate(spec["markers"]):
            hl = m.get("highlight")
            k = ramp(f, dur * 0.35, dur * 0.75, ease_out) if hl else 1
            x = L * (0.02 + (m["pos"] - 0.02) * k) if hl else m["pos"] * L
            o = ramp(f, dur * 0.3, dur * 0.35) if hl else ramp(f, 12 + i * 5, 22 + i * 5)
            if o <= 0:
                continue
            r = 16 if hl else 10
            cx = OX + x
            d.ellipse([cx - r, OY - r, cx + r, OY + r], fill=hexc(PALETTE["amber"] if hl else GOLD, o), outline=hexc(NIGHT, o), width=2)
            tt = text_tile(m["label"], "serif", 44 if hl else 34, 600 if hl else 400, False, hexc(PALETTE["amber"] if hl else CREAM))
            paste(lay, tt.img, cx - tt.w / 2 - tt.ox, OY + (-36 if i % 2 == 0 else 56) - tt.asc - tt.oy, o)
        items = [Box(lay, 100, 100, L + 300, 360)]
        if spec.get("caption"):
            items.append(T(spec["caption"], "serif", 30, "rgba(239,227,198,0.65)", italic=True).with_fx(**reveal(f, 10)))
        center_on(img, col(items, gap=40))
    elif kind == "links":
        pairs = spec["pairs"]
        step = dur * 0.6 / max(1, len(pairs))
        items = []
        for i, p in enumerate(pairs):
            k = ramp(f, 10 + i * step, 24 + i * step, ease_out)
            gl = ramp(f, 24 + i * step, 36 + i * step)
            glow = set(p.get("glow") or [])

            def word(s):
                cols_ = tuple((hexc(PALETTE["goldBright"]) if (j in glow and gl > 0) else hexc(CREAM)) for j in range(len(s)))
                g = (20 * gl, hexc("rgba(243,213,138,1)", gl)) if glow and gl > 0.02 else None
                return T(s, "serif", 84, CREAM, colors=cols_, glow=g)
            wf, wt = word(p["from"]), word(p["to"])
            arr = Image.new("RGBA", (300, 80), (0, 0, 0, 0))
            ad = ImageDraw.Draw(arr)
            xe = 20 + 10 + 230 * k
            ad.line([(30, 40), (xe, 40)], fill=hexc(GOLD), width=3)
            if k > 0:
                ad.line([(xe - 16, 30), (xe, 40), (xe - 16, 50)], fill=hexc(GOLD, k), width=3, joint="curve")
            left = Box(wf.img, wf.ox - (420 - wf.w), wf.oy, 420, wf.h)
            right = Box(wt.img, wt.ox, wt.oy, 420, wt.h).with_fx(opacity=k)
            items.append(row([left, Box(arr, 20, 20, 260, 40), right], gap=30).with_fx(opacity=ramp(f, 4 + i * step, 12 + i * step)))
        if spec.get("caption"):
            items.append(T(spec["caption"], "serif", 34, GOLD, italic=True).with_fx(**reveal(f, dur * 0.6)))
        center_on(img, col(items, gap=70))
    elif kind == "slots":
        cnt = spec["count"]
        glyphs = list(spec.get("glyphs") or "")
        bx = []
        for i in range(cnt):
            k = ramp(f, 8 + i * 9, 18 + i * 9, ease_out)
            s = Image.new("RGBA", (150 + 120, 150 + 120), (0, 0, 0, 0))
            sd = ImageDraw.Draw(s)
            if k > 0:
                gl = Image.new("RGBA", s.size, (0, 0, 0, 0))
                ImageDraw.Draw(gl).rounded_rectangle([60, 60, 210, 210], radius=8, outline=(217, 178, 95, int(255 * 0.5 * k)), width=14)
                s.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14 * k + 0.1)))
            sd.rounded_rectangle([60, 60, 210, 210], radius=8, fill=(217, 178, 95, int(255 * 0.28 * k)), outline=hexc(GOLD), width=3)
            if i < len(glyphs):
                t = T(glyphs[i], "serif", 70, CREAM)
                draw_box(s, t, 135 - t.w / 2, 135 - t.h / 2)
            bx.append(Box(s, 60, 60, 150, 150))
        center_on(img, col([row(bx, gap=34), T(spec.get("label", ""), "display", 64, GOLD).with_fx(**reveal(f, cnt * 9 + 10))], gap=50))
    elif kind == "morph":
        st = spec["stages"]
        n = len(st)
        seg = dur / n
        icons = {
            "indus": "M-60 -60 h120 v120 h-120z M-40 -40 h10 M-10 -40 v-8 M15 -40 h15 M-40 30 q20 -40 70 -30 M-30 30 v24 M25 20 v34",
            "shield": "M-60 -70 H60 V0 Q60 50 0 75 Q-60 50 -60 0Z M0 -70 V75 M-60 -10 H60",
            "road": "M0 -80 L80 0 L0 80 L-80 0Z M-20 30 V-10 Q-20 -25 0 -25 H20 M8 -38 L22 -25 L8 -12",
        }
        for i, s in enumerate(st):
            o = ramp(f, i * seg - 6, i * seg + 8) * (1 if i == n - 1 else 1 - ramp(f, (i + 1) * seg - 6, (i + 1) * seg + 8))
            if o <= 0:
                continue
            kind_, _, rest = s.partition(":")
            ic = Image.new("RGBA", (360 * 2, 360 * 2), (0, 0, 0, 0))
            idr = ImageDraw.Draw(ic)
            sc = 1.5 * 2
            for P, closed in svg_path(icons.get(kind_, icons["indus"])):
                Q = xform(P, 360, 360, sc)
                if closed:
                    Q = Q + [Q[0]]
                idr.line(Q, fill=hexc(GOLD), width=int(5 * sc), joint="curve")
                for q in (Q[0], Q[-1]):
                    r = 2.5 * sc
                    idr.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=hexc(GOLD))
            ic = ic.resize((360, 360), Image.LANCZOS)
            b = col([Box(ic, 0, 0, 360, 360), T(rest, "serif", 54, CREAM, italic=True)], gap=40).with_fx(opacity=o)
            center_on(img, b)
    elif kind == "imagepair":
        kl, kr = ramp(f, 0, 18, ease_out), ramp(f, 8, 26, ease_out)
        from .artefact import thumb
        cols_ = []
        for im, lab, k, dr in ((spec["left"], spec.get("leftLabel", ""), kl, -1), (spec["right"], spec.get("rightLabel", ""), kr, 1)):
            th = thumb(im, 760, 560, f, base_dir)
            fr = Image.new("RGBA", (780, 580), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fr)
            fr.paste(th, (10, 10))
            fd.rectangle([0, 0, 779, 579], outline=hexc(GOLD), width=2)
            cols_.append(col([Box(fr, 0, 0, 780, 580), T(lab, "display", 52, GOLD)], gap=26).with_fx(opacity=k, dx=(1 - k) * 200 * dr))
        center_on(img, row(cols_, gap=70))
    elif kind == "syllables":
        fam = "linb" if spec.get("script") == "linb" else "lina"
        glyphs = list(spec.get("glyphs") or "")
        syl = spec["syllables"]
        step = dur * 0.6 / max(1, len(syl))
        items = []
        if spec.get("image"):
            from .artefact import thumb
            th = thumb(spec["image"], 1100, 430, f, base_dir)
            items.append(Box(th.convert("RGBA"), 0, 0, 1100, 430))
        cells = []
        for i, s in enumerate(syl):
            k = ramp(f, 10 + i * step, 18 + i * step, ease_out)
            cells.append(col([T(glyphs[i], fam, 86, CREAM) if i < len(glyphs) else None,
                              T(s, "serif", 48, GOLD).with_fx(opacity=k, scale=0.6 + 0.4 * k)], gap=6))
        items.append(row(cells, gap=40))
        center_on(img, col(items, gap=30))
    elif kind == "journal":
        def snap(at):
            k = ramp(f, at, at + 5)
            return dict(opacity=k, scale=1.15 - 0.15 * k)
        center_on(img, col([
            T(spec["journal"], "serif", 170, CREAM, weight=600, spacing=0.02).with_fx(**snap(6)),
            T(spec.get("year", ""), "display", 64, GOLD).with_fx(**snap(16)),
            T(spec["title"], "serif", 40, CREAM, italic=True, maxw=1300).with_fx(**snap(26)) if spec.get("title") else None,
            T(spec["authors"], "serif", 34, "rgba(239,227,198,0.75)").with_fx(**snap(34)) if spec.get("authors") else None,
        ], gap=24))
    elif kind == "names":
        # A list of names that appear one by one, timed to the narration (start/step are fractions of the beat).
        names = spec["names"]
        st, step = spec.get("start", 0.25) * dur, spec.get("step", 0.12) * dur
        items = [T(spec["caption"], "serif", 36, GOLD, italic=True, spacing=0.04).with_fx(**reveal(f, 4))] if spec.get("caption") else []
        items += [T(n, "display", 80, CREAM, spacing=0.08, glow=(18, hexc("rgba(217,178,95,0.25)"))).with_fx(**reveal(f, st + i * step, 12))
                  for i, n in enumerate(names)]
        center_on(img, col(items, gap=20))
    elif kind == "endscreen":
        img = _end_bg().copy()
        tiles = []
        for i, t in enumerate(spec["tiles"]):
            k = ramp(f, 6 + i * 8, 24 + i * 8, ease_out)
            s = Image.new("RGBA", (640, 360), (0, 0, 0, 0))
            sd = ImageDraw.Draw(s)
            sd.rectangle([0, 0, 639, 359], fill=(18, 13, 8, 217), outline=hexc(GOLD), width=3)
            tb = T(t, "display", 46, CREAM, maxw=580, lh=1.2)
            draw_box(s, tb, 320 - tb.w / 2, 180 - tb.h / 2)
            tiles.append(Box(s, 0, 0, 640, 360).with_fx(opacity=k, dy=(1 - k) * 80))
        lg = Image.new("RGBA", (130, 130), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lg)
        ld.ellipse([1, 1, 128, 128], fill=hexc(NIGHT), outline=hexc(GOLD), width=3)
        hu = T("HU", "display", 44, GOLD)
        draw_box(lg, hu, 65 - hu.w / 2, 65 - hu.h / 2)
        brand = row([Box(lg, 0, 0, 130, 130), T(spec.get("channel", ""), "display", 56, CREAM)], gap=30).with_fx(**reveal(f, 30))
        center_on(img, col([row(tiles, gap=80), brand], gap=50))
    return img if (W, H) == (DW, DH) else img.resize((W, H), Image.LANCZOS)


def p_val(spec, i):
    return spec["pairs"][i]["value"]


@lru_cache(maxsize=2)
def _end_bg():
    im = load_image(str(PUBLIC / "epic/parchment.jpg"), DW, DH)
    a = np.asarray(im, np.float32)
    # sepia(0.3) then brightness(0.55)
    sep = np.array([[0.393, 0.769, 0.189], [0.349, 0.686, 0.168], [0.272, 0.534, 0.131]])
    M = 0.7 * np.eye(3) + 0.3 * sep
    a = (a @ M.T) * 0.55
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


@lru_cache(maxsize=2)
def _graph_paper():
    a = np.empty((DH, DW, 3), np.float32)
    a[:] = (0xe9, 0xe2, 0xcf)
    line = np.array([70, 110, 140], np.float32)
    for y in range(0, DH, 24):
        a[y] = a[y] * 0.82 + line * 0.18
    for x in range(0, DW, 24):
        a[:, x] = a[:, x] * 0.82 + line * 0.18
    v = radial_alpha(DW, DH, 0.5, 0.5, [(0, 0.0), (0.5, 0.0), (1.0, 0.45)])
    a = a * (1 - v[..., None]) + np.array([60, 40, 20], np.float32) * v[..., None]
    return Image.fromarray(a.astype(np.uint8))


def grid(spec, f, dur):
    img = _graph_paper().copy()
    R, C = len(spec["rows"]), len(spec["cols"])
    cw, ch = 190, 120
    gw, gh = cw * (C + 1), ch * (R + 1)
    draw = ramp(f, 4, dur * (0.25 if spec.get("fill") else 0.7), ease_out)
    fill_at = spec.get("fillAt", 0.2) * dur
    greek = spec.get("greek") or []
    gb = None
    if greek:
        gb = row([T(g, "serif", 48, "rgba(40,60,90,0.55)", italic=True).with_fx(**reveal(f, dur * 0.55 + i * 8, 20)) for i, g in enumerate(greek)], gap=60)
    tot = gh + 40 + ((30 + gb.h) if gb else 0)
    x0 = (DW - (gw + 40)) / 2 + 20
    y0 = (DH - tot) / 2 + 20
    d = ImageDraw.Draw(img, "RGBA")
    ink = hexc("#2d3c4a")
    for i in range(R + 2):
        L = gw * clamp01(draw * 1.3 - i * 0.05)
        if L > 0:
            d.line([(x0, y0 + i * ch), (x0 + L, y0 + i * ch)], fill=ink, width=3 if i == 1 else 2)
    for i in range(C + 2):
        L = gh * clamp01(draw * 1.3 - i * 0.05)
        if L > 0:
            d.line([(x0 + i * cw, y0), (x0 + i * cw, y0 + L)], fill=ink, width=3 if i == 1 else 2)
    red = hexc("#7a2a1a")
    for i, c in enumerate(spec["cols"]):
        tt = text_tile(c, "serif", 52, 400, False, red)
        paste(img, tt.img, x0 + (i + 1.5) * cw - tt.w / 2 - tt.ox, y0 + ch * 0.66 - tt.asc - tt.oy, ramp(f, 10 + i * 3, 20 + i * 3))
    for i, r in enumerate(spec["rows"]):
        tt = text_tile(r, "serif", 52, 400, False, red)
        paste(img, tt.img, x0 + cw / 2 - tt.w / 2 - tt.ox, y0 + (i + 1.66) * ch - tt.asc - tt.oy, ramp(f, 14 + i * 3, 24 + i * 3))
    for i, q in enumerate(spec.get("fill") or []):
        k = ramp(f, fill_at + i * 4, fill_at + i * 4 + 8, ease_out)
        if k <= 0:
            continue
        cx, cy = x0 + (q["c"] + 1.5) * cw, y0 + (q["r"] + 1.5) * ch
        s = 0.7 + 0.3 * k
        g = text_tile(q["glyph"], "serif", 58 * s, 400, False, hexc("#1f2a33"))
        paste(img, g.img, cx - g.w / 2 - g.ox, cy + 8 * s - g.asc - g.oy, k)
        v = text_tile(q["value"], "serif", 28 * s, 400, False, red)
        paste(img, v.img, cx - v.w / 2 - v.ox, cy + 48 * s - v.asc - v.oy, k)
    if gb:
        draw_box(img, gb, DW / 2 - gb.w / 2, y0 - 20 + gh + 40 + 30)
    return img

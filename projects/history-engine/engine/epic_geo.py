"""Prepare the map geometry the epic renderer reads from remotion/public/geo/.

land_hi.json is Natural Earth 1:10m land, simplified (Douglas-Peucker) so close-up maps
(Crete, London) keep a believable coastline while staying small enough to draw every frame.

  python -m engine.epic_geo path/to/ne_10m_land.geojson
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from .config import REMOTION_DIR


def _dp(pts: list[list[float]], eps: float) -> list[list[float]]:
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay = pts[a]
        bx, by = pts[b]
        dx, dy = bx - ax, by - ay
        n2 = dx * dx + dy * dy or 1e-12
        best, bi = -1.0, -1
        for i in range(a + 1, b):
            px, py = pts[i]
            t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / n2))
            ex, ey = ax + t * dx - px, ay + t * dy - py
            d = ex * ex + ey * ey
            if d > best:
                best, bi = d, i
        if bi > 0 and best > eps * eps:
            keep[bi] = True
            stack += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]


def simplify_land(src: Path, eps: float = 0.006, min_extent: float = 0.03) -> dict:
    data = json.loads(src.read_text())
    out = []
    for f in data["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        new_polys = []
        for poly in polys:
            rings = []
            for ring in poly:
                xs = [p[0] for p in ring]
                ys = [p[1] for p in ring]
                if max(xs) - min(xs) < min_extent and max(ys) - min(ys) < min_extent:
                    continue
                r = [[round(x, 3), round(y, 3)] for x, y in _dp(ring, eps)]
                if len(r) >= 4:
                    rings.append(r)
            if rings:
                new_polys.append(rings)
        if new_polys:
            out.append({"type": "Feature", "properties": {}, "geometry": {"type": "MultiPolygon", "coordinates": new_polys}})
    return {"type": "FeatureCollection", "features": out}


if __name__ == "__main__":
    fc = simplify_land(Path(sys.argv[1]))
    dst = REMOTION_DIR / "public" / "geo" / "land_hi.json"
    dst.write_text(json.dumps(fc, separators=(",", ":")))
    print(dst, dst.stat().st_size // 1024, "KB")

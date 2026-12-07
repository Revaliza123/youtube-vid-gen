"""Generate the procedural textures the epic renderer uses (parchment, dark card
paper, film grain). Deterministic: same seed -> same files. Run once per checkout:

    python -m engine.epic_textures            # writes remotion/public/epic/*.png|jpg
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parents[1] / "remotion" / "public" / "epic"


def _fbm(h: int, w: int, rng: np.random.Generator, octaves: int = 6) -> np.ndarray:
    """Fractal value noise in 0..1 built from upsampled random grids."""
    acc = np.zeros((h, w), np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        gh, gw = max(2, h >> (7 - o)), max(2, w >> (7 - o))
        g = rng.random((gh, gw)).astype(np.float32)
        layer = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
        acc += layer * amp
        total += amp
        amp *= 0.55
    acc /= total
    acc = (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)
    return acc


def parchment(w: int = 1920, h: int = 1080, seed: int = 7) -> Image.Image:
    rng = np.random.default_rng(seed)
    n = _fbm(h, w, rng)
    blot = _fbm(h, w, rng, 4)
    fine = rng.random((h, w)).astype(np.float32)
    base = np.array([226, 207, 168], np.float32)  # warm vellum
    dark = np.array([170, 135, 88], np.float32)
    mix = 0.55 * n + 0.35 * blot + 0.10 * fine
    img = base[None, None] * (1 - mix[..., None] * 0.55) + dark[None, None] * (mix[..., None] * 0.55)
    # burnt edges
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.minimum.reduce([xx / w, (w - xx) / w, yy / h, (h - yy) / h])
    edge = np.clip(1 - d / 0.09, 0, 1) ** 2 * (0.6 + 0.4 * blot)
    img *= (1 - 0.45 * edge[..., None])
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))


def dark_paper(w: int = 1920, h: int = 1080, seed: int = 11) -> Image.Image:
    rng = np.random.default_rng(seed)
    n = _fbm(h, w, rng)
    blot = _fbm(h, w, rng, 3)
    base = np.array([38, 30, 22], np.float32)
    hi = np.array([78, 60, 40], np.float32)
    mix = np.clip(0.6 * n + 0.4 * blot, 0, 1)
    img = base[None, None] * (1 - mix[..., None]) + hi[None, None] * mix[..., None]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    img *= (1.1 - 0.55 * np.clip(r, 0, 1.4)[..., None])
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def sea(w: int = 1920, h: int = 1080, seed: int = 3) -> Image.Image:
    rng = np.random.default_rng(seed)
    n = _fbm(h, w, rng)
    base = np.array([150, 168, 160], np.float32)  # faded sea-green
    dark = np.array([104, 126, 124], np.float32)
    img = base[None, None] * (1 - n[..., None] * 0.6) + dark[None, None] * (n[..., None] * 0.6)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))


def clay(w: int = 1024, h: int = 1024, seed: int = 5) -> Image.Image:
    rng = np.random.default_rng(seed)
    n = _fbm(h, w, rng)
    fine = rng.random((h, w)).astype(np.float32)
    base = np.array([176, 136, 98], np.float32)
    dark = np.array([110, 80, 55], np.float32)
    mix = 0.75 * n + 0.25 * fine
    img = base[None, None] * (1 - mix[..., None] * 0.6) + dark[None, None] * mix[..., None] * 0.6
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def grain(size: int = 512, seed: int = 1) -> Image.Image:
    """Tileable mid-grey noise with alpha, overlaid with mix-blend overlay."""
    rng = np.random.default_rng(seed)
    g = rng.normal(0.5, 0.18, (size, size)).clip(0, 1)
    rgb = (g * 255).astype(np.uint8)
    a = np.full((size, size), 255, np.uint8)
    return Image.fromarray(np.dstack([rgb, rgb, rgb, a]), "RGBA")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    parchment().save(OUT / "parchment.jpg", quality=90)
    dark_paper().save(OUT / "dark_paper.jpg", quality=90)
    sea().save(OUT / "sea.jpg", quality=88)
    clay().save(OUT / "clay.jpg", quality=88)
    for i in range(4):
        grain(seed=i + 1).save(OUT / f"grain{i}.png")
    print(f"textures -> {OUT}")


if __name__ == "__main__":
    main()

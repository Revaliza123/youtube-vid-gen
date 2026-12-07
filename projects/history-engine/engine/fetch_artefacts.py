"""Find openly licensed museum photos for the ARTEFACT beats of an EpicDoc episode.

For every image in beat_specs.py that has a `query`, searches Wikimedia Commons, keeps only
public-domain / CC0 / CC BY / CC BY-SA files, downloads the best match to assets/artefacts/
and records title, author, licence and source in assets/artefacts/credits.json.
build_epic.py then uses the photo instead of the stand-in and puts the credit on screen.

Always look over the picks (assets/artefacts/credits.json + the files) before upload:
search results can be the wrong object. To force a file, put it in assets/artefacts/ and
edit its entry in credits.json by hand ("locked": true keeps it on the next run).

  python -m engine.cli epic-fetch --project ../bronze-age-writing-doc
"""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Iterator

from .config import HTTP_HEADERS

API = "https://commons.wikimedia.org/w/api.php"
OK_LICENCES = ("public domain", "pd", "cc0", "cc by", "cc-by")
BAD_LICENCES = ("nc", "nd", "fair use", "non-free")


def iter_images(obj: Any) -> Iterator[dict[str, Any]]:
    if isinstance(obj, dict):
        if "query" in obj and "title" in obj:
            yield obj
        for v in obj.values():
            yield from iter_images(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from iter_images(v)


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


def _get(params: dict[str, str]) -> dict[str, Any]:
    url = API + "?" + urllib.parse.urlencode({**params, "format": "json"})
    req = urllib.request.Request(url, headers=HTTP_HEADERS)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def _strip(html: str | None) -> str:
    return re.sub(r"<[^>]+>", "", html or "").strip()


def licence_ok(lic: str) -> bool:
    l = lic.lower()
    if any(b in l.replace("-", " ").split() for b in BAD_LICENCES) or "non-commercial" in l or "noncommercial" in l:
        return False
    return any(l.startswith(o) or o in l for o in OK_LICENCES)


def search(query: str, limit: int = 12) -> list[dict[str, Any]]:
    data = _get({
        "action": "query", "generator": "search", "gsrsearch": f"{query} filetype:bitmap", "gsrnamespace": "6",
        "gsrlimit": str(limit), "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": "2400",
    })
    pages = sorted((data.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 99))
    out = []
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = _strip(meta.get("LicenseShortName", {}).get("value"))
        if not licence_ok(lic) or ii.get("width", 0) < 900:
            continue
        out.append({
            "file_title": p["title"],
            "url": ii.get("thumburl") or ii.get("url"),
            "source": ii.get("descriptionurl"),
            "author": _strip(meta.get("Artist", {}).get("value"))[:120],
            "licence": lic,
            "licence_url": meta.get("LicenseUrl", {}).get("value", ""),
            "width": ii.get("width"),
        })
    return out


def fetch_artefacts(episode_dir: Path) -> Path:
    from .build_epic import load_specs

    specs = load_specs(episode_dir / "beat_specs.py").SPECS
    dst = episode_dir / "assets" / "artefacts"
    dst.mkdir(parents=True, exist_ok=True)
    credits_path = dst / "credits.json"
    credits: dict[str, Any] = json.loads(credits_path.read_text()) if credits_path.exists() else {}
    queries = sorted({img["query"] for img in iter_images(specs)})
    for q in queries:
        if credits.get(q, {}).get("locked"):
            continue
        try:
            hits = search(q)
        except Exception as e:  # network trouble: keep going, report at the end
            print(f"[artefacts] {q!r}: search failed ({e})")
            continue
        if not hits:
            print(f"[artefacts] {q!r}: no openly licensed photo found")
            continue
        h = hits[0]
        ext = ".png" if h["url"].lower().endswith(".png") else ".jpg"
        name = slugify(q) + ext
        req = urllib.request.Request(h["url"], headers=HTTP_HEADERS)
        with urllib.request.urlopen(req, timeout=120) as r:
            (dst / name).write_bytes(r.read())
        credits[q] = {"file": name, **h, "alternatives": [x["source"] for x in hits[1:5]]}
        print(f"[artefacts] {q!r} -> {name} ({h['licence']}, {h['author'][:40]})")
    credits_path.write_text(json.dumps(credits, indent=1, ensure_ascii=False))
    # a ready-made credits block for the YouTube description
    lines = ["Image credits (Wikimedia Commons):"]
    for q, c in credits.items():
        lines.append(f"- {c['file_title'].removeprefix('File:')}: {c['author'] or 'unknown'}, {c['licence']} — {c['source']}")
    (episode_dir / "build").mkdir(exist_ok=True)
    (episode_dir / "build" / "description_credits.txt").write_text("\n".join(lines) + "\n")
    return credits_path


def apply_credits(specs: dict[str, Any], episode_dir: Path) -> None:
    """Point every image with a fetched photo at it (called by build_epic)."""
    path = episode_dir / "assets" / "artefacts" / "credits.json"
    if not path.exists():
        return
    credits = json.loads(path.read_text())
    for img in iter_images(specs):
        c = credits.get(img["query"])
        if not c or not (episode_dir / "assets" / "artefacts" / c["file"]).exists():
            continue
        img["src"] = f"artefacts/{c['file']}"
        img["credit"] = c.get("author") or ""
        img["licence"] = c.get("licence", "")
        if img.get("rights") == "missing":
            img["rights"] = "check"

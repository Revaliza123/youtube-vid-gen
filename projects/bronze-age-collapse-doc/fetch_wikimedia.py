import json
import re
import time
from pathlib import Path
import requests

BASE_DIR = Path(__file__).resolve().parent
IMAGES_DIR = BASE_DIR / "assets" / "images"
MANIFEST_PATH = BASE_DIR / "wikimedia_sources.json"

HEADERS = {
    "User-Agent": "HistoryUnfoldedDocumentary/1.0 (https://example.org; educational documentary)"
}

SUBJECT_QUERIES = {
    "ugarit_ruins": "Ras Shamra Ugarit ruins Syria",
    "amarna_site": "Amarna Akhetaten ruins Egypt",
    "amarna_letter": "Amarna letter EA cuneiform tablet",
    "uluburun_ingots": "Uluburun oxhide copper ingot Bodrum",
    "uluburun_ship": "Uluburun shipwreck replica Bodrum",
    "uluburun_artifacts": "Uluburun glass ingots scarab Bodrum",
    "hittite_tablet_real": "Hittite cuneiform tablet British Museum",
    "merneptah_stele": "Merneptah Stele Cairo Museum",
    "pylos_palace": "Palace of Nestor Pylos",
    "linear_b_pylos": "Linear B tablet Pylos",
    "mycenae_lion_gate": "Lion Gate Mycenae",
    "medinet_habu_temple": "Medinet Habu temple Luxor",
    "medinet_habu_sea_battle": "Medinet Habu Sea Peoples naval battle relief",
    "carchemish_ankara": "Carchemish relief Museum Anatolian Civilizations Ankara",
    "ashkelon_park": "Tel Ashkelon National Park",
    "sea_of_galilee": "Sea of Galilee Tiberias landscape",
    "mycenae_ruins": "Mycenae archaeological site Greece",
    "homer_bust": "Homer bust British Museum",
    "tyre_ruins": "Tyre Al-Mina ruins Lebanon",
}


def strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text or "").strip()


def search_commons(query: str, limit: int = 8) -> list[dict]:
    url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": f"filetype:bitmap {query}",
        "gsrnamespace": 6,
        "gsrlimit": limit,
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": 1920,
    }
    resp = requests.get(url, params=params, headers=HEADERS, timeout=25)
    resp.raise_for_status()
    pages = resp.json().get("query", {}).get("pages", {})
    results = []
    for page in pages.values():
        infos = page.get("imageinfo", [])
        if not infos:
            continue
        info = infos[0]
        mime = info.get("mime", "")
        if mime not in ("image/jpeg", "image/png", "image/webp"):
            continue
        w = info.get("width", 0)
        h = info.get("height", 0)
        if w < 700 or h < 450:
            continue
        aspect = w / max(h, 1)
        if aspect < 0.65:
            continue
        meta = info.get("extmetadata", {})
        author = strip_html(meta.get("Artist", {}).get("value", "Wikimedia Commons contributor"))
        lic = strip_html(meta.get("LicenseShortName", {}).get("value", "CC / Public Domain"))
        results.append(
            {
                "title": page.get("title", ""),
                "dl_url": info.get("thumburl") or info.get("url"),
                "source_url": info.get("descriptionurl") or info.get("url"),
                "author": author[:120],
                "license": lic[:80],
                "width": w,
                "height": h,
                "aspect": round(aspect, 2),
            }
        )
    results.sort(key=lambda x: (x["aspect"] >= 1.2, x["width"]), reverse=True)
    return results


def download_image(url: str, dest: Path) -> bool:
    try:
        r = requests.get(url, headers=HEADERS, timeout=30)
        r.raise_for_status()
        dest.write_bytes(r.content)
        return dest.stat().st_size > 12_000
    except Exception as exc:
        print(f"  Download failed ({url}): {exc}")
        return False


def main():
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    results = {}

    for key, query in SUBJECT_QUERIES.items():
        print(f"[{key}] Searching: {query}")
        try:
            cands = search_commons(query, limit=8)
        except Exception as exc:
            print(f"  Error: {exc}")
            continue
        if not cands:
            print("  No candidates.")
            continue
        picked = cands[0]
        ext = ".png" if ".png" in picked["dl_url"].lower() else ".jpg"
        out_path = IMAGES_DIR / f"wm_{key}{ext}"
        ok = out_path.exists() and out_path.stat().st_size > 12_000
        if not ok:
            ok = download_image(picked["dl_url"], out_path)
        if ok:
            results[key] = {
                "file": f"assets/images/{out_path.name}",
                "url": picked["source_url"],
                "author": picked["author"] or "Wikimedia Commons contributor",
                "license": picked["license"] or "Public Domain / CC",
                "title": picked["title"],
            }
            print(f"  Saved {out_path.name} ({picked['width']}x{picked['height']}) [{picked['license']}]")
        time.sleep(0.25)

    MANIFEST_PATH.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Done! Downloaded {len(results)}/{len(SUBJECT_QUERIES)} Wikimedia subjects.")


if __name__ == "__main__":
    main()

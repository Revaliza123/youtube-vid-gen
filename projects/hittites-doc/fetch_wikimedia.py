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

# Targeted Wikimedia Commons queries mapped to specific subjects in the script
SUBJECT_QUERIES = {
    "un_treaty_copper": "Kadesh treaty United Nations New York",
    "istanbul_treaty_tablet": "Treaty of Kadesh Istanbul Archaeology Museum",
    "hattusa_ruins_wide": "Hattusa Bogazkale ruins",
    "hattusa_lion_gate": "Lion Gate Hattusa",
    "hattusa_kings_gate": "King's Gate Hattusa",
    "hattusa_yerkapi_walls": "Yerkapi Hattusa walls",
    "yazilikaya_reliefs": "Yazilikaya twelve gods relief",
    "texier_engraving": "Charles Texier Bogazkoy",
    "bogazkoy_excavation": "Bogazkoy excavation Winckler",
    "cuneiform_tablet": "Hittite cuneiform tablet Bogazkoy",
    "bedrich_hrozny": "Bedrich Hrozny",
    "archibald_sayce": "Archibald Henry Sayce",
    "old_bible": "Gutenberg Bible open page candlelight",
    "hattusa_temple_ruins": "Great Temple Hattusa",
    "hattite_relief_king": "Hittite relief king warrior",
    "kadesh_karnak": "Karnak Treaty of Kadesh",
    "kadesh_abu_simbel": "Abu Simbel Battle of Kadesh Ramesses",
    "hittite_seal": "Hittite stamp seal Puduhepa",
    "carchemish_relief": "Carchemish Hittite relief",
    "ancient_iron_sword": "Ancient iron dagger Anatolia bronze age",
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
        desc_url = info.get("descriptionurl") or info.get("url")
        dl_url = info.get("thumburl") or info.get("url")
        results.append(
            {
                "title": page.get("title", ""),
                "dl_url": dl_url,
                "source_url": desc_url,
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
            print(f"  Search error: {exc}")
            continue

        if not cands:
            print(f"  No suitable candidates found.")
            continue

        picked = cands[0]
        ext = ".png" if ".png" in picked["dl_url"].lower() else ".jpg"
        out_path = IMAGES_DIR / f"wm_{key}{ext}"
        if out_path.exists() and out_path.stat().st_size > 12_000:
            ok = True
        else:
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

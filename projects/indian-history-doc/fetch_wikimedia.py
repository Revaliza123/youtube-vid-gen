import json
import time
from pathlib import Path
import requests

BASE_DIR = Path(__file__).resolve().parent
IMAGES_DIR = BASE_DIR / "assets" / "images"
MANIFEST_PATH = BASE_DIR / "media_manifest.json"

HEADERS = {
    "User-Agent": "HistoryUnfoldedDocumentary/1.0 (https://example.org; educational documentary)"
}

# Curated Wikimedia Commons search queries per beat (multiple shots per beat)
BEAT_QUERIES = {
    "hook_01": [
        "Mohenjo-daro ruins street drain",
        "Mohenjo-daro Great Bath brick",
        "Mohenjo-daro archaeological site Pakistan",
    ],
    "hook_02": [
        "Antique map of India Hindostan 18th century",
        "Old map Indian subcontinent",
    ],
    "indus_01": [
        "Harappa archaeological site ruins",
        "Indus Valley weights stone museum",
        "Lothal dockyard archaeological site",
    ],
    "indus_02": [
        "Indus Valley seal Pashupati unicorn",
        "Mohenjo-daro steatite seal",
    ],
    "indus_03": [
        "Indus river dry landscape Pakistan",
        "Thar desert cracked earth",
    ],
    "vedic_01": [
        "Vedic fire ritual yajna flames",
        "Rigveda manuscript Sanskrit",
    ],
    "vedic_02": [
        "Ganges river plain aerial India",
        "Varanasi Ganges dawn landscape",
    ],
    "buddha_01": [
        "Mahabodhi Temple Bodh Gaya Bodhi tree",
        "Buddha statue Gandhara museum",
        "Mahavira Jain sculpture museum",
    ],
    "maurya_01": [
        "Alexander Porus Hydaspes painting",
        "Jhelum river Punjab landscape",
    ],
    "maurya_02": [
        "Maurya Empire Pataliputra ruins Kumhrar",
        "Barabar Caves Maurya",
    ],
    "maurya_03": [
        "Dhauli peace pagoda Kalinga Odisha",
        "Ashoka rock edict inscription",
    ],
    "maurya_04": [
        "Lion Capital of Ashoka Sarnath museum",
        "Ashoka Pillar Vaishali",
        "State Emblem of India Sarnath",
    ],
    "classical_01": [
        "Roman gold coins India Muziris museum",
        "Silk Road mountain caravan Karakorum",
    ],
    "classical_02": [
        "Ajanta Caves paintings mural",
        "Nalanda University ruins Bihar",
        "Gupta Empire sculpture museum",
    ],
    "classical_03": [
        "Bakhshali manuscript zero",
        "Arabic numerals manuscript medieval",
    ],
    "chola_01": [
        "Brihadeeswarar Temple Thanjavur tower",
        "Brihadeeswarar Temple golden hour",
        "Chola bronze Nataraja museum",
    ],
    "mughal_01": [
        "Qutb Minar Delhi India",
        "Hampi Vijayanagara ruins sunset",
        "Vittala Temple Hampi stone chariot",
    ],
    "mughal_02": [
        "Akbarnama Mughal miniature painting",
        "Taj Mahal dawn reflection",
        "Fatehpur Sikri Mughal court",
    ],
    "mughal_03": [
        "Mughal gold mohur coin",
        "Raigad Fort Maratha Shivaji",
        "Old Delhi bazaar spice market",
    ],
    "raj_01": [
        "Vasco da Gama arrival Calicut painting",
        "East India Company charter seal",
        "Battle of Plassey 1757 painting",
    ],
    "raj_02": [
        "Indian Rebellion 1857 Sepoy",
        "Residency Lucknow ruins 1857",
        "Victoria Memorial Kolkata colonial",
    ],
    "freedom_01": [
        "Indian National Congress 1885 session",
        "Mahatma Gandhi 1915 South Africa",
    ],
    "freedom_02": [
        "Gandhi Salt March 1930 Dandi",
        "Dandi beach Gujarat coast",
        "Quit India Movement 1942",
    ],
    "partition_01": [
        "Red Fort Delhi Independence 1947",
        "India Gate New Delhi dusk",
    ],
    "partition_02": [
        "Partition of India 1947 refugee train",
        "Partition of India 1947 migration",
    ],
    "partition_03": [
        "Constitution of India calligraphy manuscript",
        "Parliament House New Delhi",
    ],
    "ending_01": [
        "Mohenjo-daro sunset ruins",
        "Lion Capital of Ashoka Sarnath",
        "Brihadeeswarar Temple Thanjavur",
        "Dandi coast sunset Gujarat",
    ],
}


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
    resp = requests.get(url, params=params, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    pages = data.get("query", {}).get("pages", {})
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
        if w < 800 or h < 450:
            continue
        # Prefer landscape or near-square for 16:9
        aspect = w / max(h, 1)
        if aspect < 0.75:
            continue
        dl_url = info.get("thumburl") or info.get("url")
        results.append(
            {
                "title": page.get("title", ""),
                "url": dl_url,
                "orig_url": info.get("url"),
                "width": w,
                "height": h,
                "aspect": round(aspect, 2),
            }
        )
    # Sort by landscape preference & resolution
    results.sort(key=lambda x: (x["aspect"] >= 1.2, x["width"]), reverse=True)
    return results


def download_image(url: str, dest: Path) -> bool:
    try:
        r = requests.get(url, headers=HEADERS, timeout=30)
        r.raise_for_status()
        dest.write_bytes(r.content)
        return dest.stat().st_size > 15_000
    except Exception as exc:
        print(f"  Download failed ({url}): {exc}")
        return False


def main():
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {}
    seen_urls = set()

    for beat_id, queries in BEAT_QUERIES.items():
        print(f"[{beat_id}] Searching Wikimedia Commons...")
        beat_files = []
        for idx, q in enumerate(queries):
            try:
                candidates = search_commons(q, limit=8)
            except Exception as exc:
                print(f"  Search error for '{q}': {exc}")
                continue

            picked = None
            for cand in candidates:
                if cand["orig_url"] not in seen_urls:
                    picked = cand
                    break
            if not picked and candidates:
                picked = candidates[0]

            if picked:
                ext = ".png" if ".png" in picked["url"].lower() else ".jpg"
                out_file = IMAGES_DIR / f"{beat_id}_{idx+1}{ext}"
                if out_file.exists() and out_file.stat().st_size > 15_000:
                    seen_urls.add(picked["orig_url"])
                    beat_files.append(f"assets/images/{out_file.name}")
                    print(f"  Cached {out_file.name}")
                elif download_image(picked["url"], out_file):
                    seen_urls.add(picked["orig_url"])
                    beat_files.append(f"assets/images/{out_file.name}")
                    print(f"  Downloaded {out_file.name} ({picked['width']}x{picked['height']})")
            time.sleep(0.25)

        manifest[beat_id] = beat_files

    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    missing = [k for k, v in manifest.items() if not v]
    print(f"Done! {sum(len(v) for v in manifest.values())} images ready. Beats with 0 images: {missing}")


if __name__ == "__main__":
    main()

import json
import time
from pathlib import Path
from fetch_wikimedia import search_commons, download_image, IMAGES_DIR, MANIFEST_PATH

EXTRA_QUERIES = {
    "un_headquarters": "United Nations Headquarters New York",
    "old_bible_page": "1611 King James Bible page",
    "uriah_painting": "Uriah David painting Lastman",
    "anatolian_plateau": "Central Anatolia steppe landscape Turkey",
    "luwian_hieroglyphs": "Luwian hieroglyphs Hittite stone",
    "hattusa_excavation_old": "Hattusa 1906 Bogazkoy",
    "hittite_tablet_2": "Hittite cuneiform tablet Museum",
    "alaca_hoyuk_standard": "Alaca Hoyuk bronze sun disc",
    "ankhesenamun": "Ankhesenamun Tutankhamun relief",
    "anatolia_road_dusk": "Anatolia landscape sunset road",
    "medinet_habu_sea_peoples": "Medinet Habu Sea Peoples relief",
    "orontes_river": "Orontes River Syria landscape",
    "hittite_chariot_relief": "Hittite chariot relief Carchemish",
    "hittite_stamp_seal": "Hittite bulla seal",
    "bronze_age_weapons": "Hittite bronze weapon museum",
    "cracked_earth_drought": "Cracked dry earth drought",
    "uluburun_ship": "Uluburun shipwreck model",
    "hattusa_upper_city": "Hattusa upper city temples",
    "bogazkoy_hills": "Bogazkale hills Turkey",
}


def main():
    existing = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    for key, query in EXTRA_QUERIES.items():
        if key in existing:
            continue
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
            existing[key] = {
                "file": f"assets/images/{out_path.name}",
                "url": picked["source_url"],
                "author": picked["author"] or "Wikimedia Commons contributor",
                "license": picked["license"] or "Public Domain / CC",
                "title": picked["title"],
            }
            print(f"  Saved {out_path.name} ({picked['width']}x{picked['height']}) [{picked['license']}]")
        time.sleep(0.25)

    MANIFEST_PATH.write_text(json.dumps(existing, indent=2), encoding="utf-8")
    print(f"Total Wikimedia subjects ready: {len(existing)}")


if __name__ == "__main__":
    main()

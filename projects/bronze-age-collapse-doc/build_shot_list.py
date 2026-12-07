import csv
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TIMELINE_PATH = BASE_DIR / "timeline.json"
WM_PATH = BASE_DIR / "wikimedia_sources.json"
OUTPUT_DIR = BASE_DIR / "output"
SHOT_LIST_JSON = BASE_DIR / "shot_list.json"


def fmt_ts(sec: float) -> str:
    s = int(round(sec))
    return f"{s // 60}:{s % 60:02d}"


def pick_shot_spec(beat_id: str, text: str) -> tuple[str, str, str]:
    """Return (image_key, threeDScene, mapOverlay) for calm 8-10s cinematic pacing."""
    t = text.lower()
    if beat_id == "cold_open_01":
        if "last king of ugarit" in t:
            return "gen_ugarit_king_letter", "", "ugarit_zoom"
        if "enemy ships" in t or "burning" in t:
            return "gen_seven_ships_dusk", "3d_sea_fleet", ""
        return "gen_ugarit_king_letter", "", ""
    if beat_id == "cold_open_02":
        if "seven ships" in t:
            return "gen_seven_ships_dusk", "", ""
        return "ugarit_ruins", "", ""
    if beat_id == "cold_open_03":
        if "almost every great power" in t or "mycenaean" in t:
            return "gen_mycenae_clean", "3d_mediterranean_map", ""
        if "hattusa" in t or "last episode" in t:
            return "gen_hattusa_clean", "", ""
        return "gen_hattusa_clean", "", ""
    if beat_id == "club_01":
        return "amarna_site", "3d_mediterranean_map", ""
    if beat_id == "club_02":
        if "amarna" in t and "villagers" in t:
            return "amarna_site", "", ""
        return "amarna_letter", "3d_cuneiform_tablet", ""
    if beat_id == "club_03":
        if "exchange gold" in t or "furnace" in t or "plentiful" in t:
            return "gen_envoy_caravan", "", ""
        if "peace treaty" in t or "kadesh" in t:
            return "istanbul_treaty_tablet", "", ""
        return "amarna_letter", "", ""
    if beat_id == "bronze_01":
        if "nine parts copper" in t or "alloy" in t:
            return "uluburun_ingots", "3d_bronze_ingot", ""
        if "cyprus" in t or "central asia" in t:
            return "uluburun_ingots", "", "copper_tin_routes"
        return "uluburun_ship", "", ""
    if beat_id == "bronze_02":
        if "sponge diver" in t or "1982" in t:
            return "gen_diver_uluburun", "", ""
        if "biscuits" in t or "copper ingots" in t or "uluburun wreck" in t:
            return "uluburun_ingots", "", ""
        if "fatal weakness" in t:
            return "uluburun_ship", "3d_trade_collapse", ""
        return "uluburun_ship", "", ""
    if beat_id == "storm_01":
        if "merneptah" in t:
            return "merneptah_stele", "", ""
        return "hittite_tablet_real", "", ""
    if beat_id == "storm_02":
        if "1208 bc" in t or "merneptah" in t:
            return "merneptah_stele", "", ""
        return "gen_seven_ships_dusk", "", ""
    if beat_id == "storm_03":
        if "destruction begins" in t:
            return "ugarit_ruins", "", "destruction_fires"
        if "pylos" in t and "fire" in t:
            return "pylos_palace", "", ""
        if "tablets" in t or "rowers" in t:
            return "linear_b_pylos", "", ""
        if "mycenae" in t or "tiryns" in t:
            return "mycenae_lion_gate", "", ""
        if "hattusa" in t or "simply disappears" in t:
            return "gen_hattusa_clean", "", ""
        return "gen_mycenae_clean", "", ""
    if beat_id == "sea_peoples_01":
        if "medinet habu" in t:
            return "medinet_habu_temple", "", ""
        if "hatti, cilicia" in t:
            return "medinet_habu_sea_battle", "", "sea_peoples_targets"
        return "medinet_habu_sea_battle", "", ""
    if beat_id == "sea_peoples_02":
        if "ox carts" in t or "migration" in t:
            return "gen_sea_peoples_oxcarts", "", ""
        if "trapped their fleet" in t or "sea battle" in t:
            return "medinet_habu_sea_battle", "3d_sea_fleet", ""
        return "medinet_habu_sea_battle", "", ""
    if beat_id == "sea_peoples_03":
        if "carchemish" in t:
            return "carchemish_ankara", "", ""
        if "ashkelon" in t or "philistines" in t or "dna" in t:
            return "ashkelon_park", "", ""
        return "medinet_habu_temple", "", ""
    if beat_id == "perfect_storm_01":
        if "sea of galilee" in t or "dry period" in t or "rain" in t:
            return "sea_of_galilee", "", ""
        return "gen_earthquake_smithy", "", ""
    if beat_id == "perfect_storm_02":
        if "pulled them down" in t or "web" in t:
            return "ugarit_ruins", "3d_trade_collapse", ""
        return "gen_earthquake_smithy", "", ""
    if beat_id == "dark_age_01":
        if "palaces" in t:
            return "gen_mycenae_clean", "", ""
        if "linear b" in t:
            return "linear_b_pylos", "", ""
        if "homer" in t:
            return "homer_bust", "", ""
        if "ramesses iii" in t or "murdered" in t:
            return "medinet_habu_temple", "", ""
        return "carchemish_ankara", "", ""
    if beat_id == "dark_age_02":
        if "iron" in t:
            return "gen_earthquake_smithy", "", ""
        if "tyre and sidon" in t or "phoenicians" in t or "alphabet" in t:
            return "tyre_ruins", "", ""
        return "carchemish_ankara", "", ""
    if beat_id == "closing_01":
        if "watched seven enemy ships" in t:
            return "gen_ugarit_king_letter", "", ""
        if "mitanni" in t:
            return "amarna_letter", "", "mitanni_zoom"
        return "gen_hattusa_clean", "", ""
    return "gen_hattusa_clean", "", ""


def main():
    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    wm = json.loads(WM_PATH.read_text(encoding="utf-8"))

    extra_assets = {
        "gen_hattusa_clean": {
            "file": "assets/images/gen_hattusa_clean.jpg",
            "url": "Original AI-generated",
            "author": "History Unfolded",
            "license": "Original AI-generated",
            "title": "Hattusa cyclopean walls at golden hour (AI-generated)",
        },
        "gen_mycenae_clean": {
            "file": "assets/images/gen_mycenae_clean.jpg",
            "url": "Original AI-generated",
            "author": "History Unfolded",
            "license": "Original AI-generated",
            "title": "Mycenae citadel at golden hour (AI-generated)",
        },
        "istanbul_treaty_tablet": {
            "file": "assets/images/wm_istanbul_treaty_tablet.jpg",
            "url": "https://commons.wikimedia.org/wiki/File:Treaty_of_Kadesh.jpg",
            "author": "Wikimedia Commons contributor",
            "license": "CC BY-SA 4.0",
            "title": "Treaty of Kadesh clay tablet, Istanbul Archaeology Museum",
        },
        "gen_ugarit_king_letter": {
            "file": "assets/images/gen_ugarit_king_letter.jpg",
            "url": "Original AI-generated",
            "author": "History Unfolded",
            "license": "Original AI-generated",
            "title": "King Ammurapi of Ugarit dictating desperate letter (AI-generated)",
        },
        "gen_seven_ships_dusk": {
            "file": "assets/images/gen_seven_ships_dusk.jpg",
            "url": "Original AI-generated",
            "author": "History Unfolded",
            "license": "Original AI-generated",
            "title": "Seven enemy Bronze Age warships at dusk (AI-generated)",
        },
        "gen_envoy_caravan": {
            "file": "assets/images/gen_envoy_caravan.jpg",
            "url": "Original AI-generated",
            "author": "History Unfolded",
            "license": "Original AI-generated",
            "title": "Royal Bronze Age envoy caravan crossing desert (AI-generated)",
        },
        "gen_diver_uluburun": {
            "file": "assets/images/gen_diver_uluburun.jpg",
            "url": "Original AI-generated",
            "author": "History Unfolded",
            "license": "Original AI-generated",
            "title": "Sponge diver discovering Uluburun copper ingots (AI-generated)",
        },
        "gen_sea_peoples_oxcarts": {
            "file": "assets/images/gen_sea_peoples_oxcarts.jpg",
            "url": "Original AI-generated",
            "author": "History Unfolded",
            "license": "Original AI-generated",
            "title": "Sea Peoples migration ox carts and warships in fog (AI-generated)",
        },
        "gen_earthquake_smithy": {
            "file": "assets/images/gen_earthquake_smithy.jpg",
            "url": "Original AI-generated",
            "author": "History Unfolded",
            "license": "Original AI-generated",
            "title": "Earthquake collapse and Bronze Age iron smithy (AI-generated)",
        },
    }
    all_assets = {**wm, **extra_assets}

    # Build raw sentence entries, then merge consecutive short sentences (< 5.0s) with same visual,
    # and split any > 9.5s shot so every shot is calmly paced at ~5–9.5 seconds!
    raw = []
    sentences = timeline["sentences"]
    for s_idx, sent in enumerate(sentences):
        beat_id = sent["beatId"]
        s_start = sent["start"]
        if s_idx + 1 < len(sentences) and sentences[s_idx + 1]["beatId"] == beat_id:
            s_end = sentences[s_idx + 1]["start"]
        else:
            beat_obj = next(b for b in timeline["beats"] if b["id"] == beat_id)
            s_end = beat_obj["endTime"]
        key, td, map_ov = pick_shot_spec(beat_id, sent["text"])
        raw.append(
            {
                "start": s_start,
                "end": s_end,
                "key": key,
                "threeDScene": td,
                "mapOverlay": map_ov,
                "beatId": beat_id,
                "text": sent["text"],
                "is_outro": beat_id == "closing_01" and s_idx == len(sentences) - 1,
            }
        )

    merged = []
    for item in raw:
        if (
            merged
            and not item["is_outro"]
            and not merged[-1]["is_outro"]
            and (item["end"] - merged[-1]["start"]) <= 9.5
            and (
                (merged[-1]["key"] == item["key"] and merged[-1]["threeDScene"] == item["threeDScene"])
                or (merged[-1]["end"] - merged[-1]["start"] < 4.2 and not item["threeDScene"] and not item["mapOverlay"])
            )
        ):
            merged[-1]["end"] = item["end"]
            merged[-1]["text"] += " " + item["text"]
            if not merged[-1]["mapOverlay"] and item["mapOverlay"]:
                merged[-1]["mapOverlay"] = item["mapOverlay"]
        else:
            merged.append(item)

    shots = []
    sources_rows = []
    shot_csv_rows = []
    seen_sources = set()

    for m in merged:
        dur = m["end"] - m["start"]
        if not m["is_outro"] and dur > 9.5:
            n_sub = int(dur // 9.0) + 1
            sub_dur = dur / n_sub
            for k in range(n_sub):
                st = round(m["start"] + k * sub_dur, 3)
                en = round(m["start"] + (k + 1) * sub_dur, 3)
                asset = all_assets.get(m["key"], all_assets["gen_hattusa_clean"])
                shots.append(
                    {
                        "start": st,
                        "end": en,
                        "file": asset["file"],
                        "beatId": m["beatId"],
                        "key": m["key"],
                        "threeDScene": m["threeDScene"] if k == 0 else "",
                        "mapOverlay": m["mapOverlay"] if k == 0 else "",
                    }
                )
                shot_csv_rows.append([fmt_ts(st), m["text"], asset["title"], asset["url"], m["threeDScene"] or m["mapOverlay"]])
                if m["key"] not in seen_sources:
                    seen_sources.add(m["key"])
                    sources_rows.append([fmt_ts(st), asset["title"], asset["url"], asset["author"], asset["license"]])
        else:
            asset = all_assets.get(m["key"], all_assets["gen_hattusa_clean"])
            shots.append(
                {
                    "start": round(m["start"], 3),
                    "end": round(m["end"], 3),
                    "file": asset["file"],
                    "beatId": m["beatId"],
                    "key": m["key"],
                    "threeDScene": m["threeDScene"],
                    "mapOverlay": m["mapOverlay"],
                }
            )
            shot_csv_rows.append([fmt_ts(m["start"]), m["text"], asset["title"], asset["url"], m["threeDScene"] or m["mapOverlay"]])
            if m["key"] not in seen_sources:
                seen_sources.add(m["key"])
                sources_rows.append([fmt_ts(m["start"]), asset["title"], asset["url"], asset["author"], asset["license"]])

    SHOT_LIST_JSON.write_text(json.dumps(shots, indent=2), encoding="utf-8")

    with (OUTPUT_DIR / "shot_list.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "sentence", "planned_visual", "source", "animation"])
        w.writerows(shot_csv_rows)

    with (OUTPUT_DIR / "sources.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "description", "URL", "author", "license"])
        w.writerows(sources_rows)

    print(f"V2 Calm Shot List: {len(shots)} shots (<=9.5s each), {len(sources_rows)} unique sources!")


if __name__ == "__main__":
    main()

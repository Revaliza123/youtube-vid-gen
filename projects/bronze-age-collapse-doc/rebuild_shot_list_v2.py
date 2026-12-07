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


# Clean, calm 8-10s visual plan per beat (matching Video 1 aesthetic + 3D historical animations)
BEAT_PLAN = {
    "cold_open_01": [
        {"key": "gen_ugarit_king_letter"},
        {"key": "3d_sea_fleet", "threeD": "3d_sea_fleet"},
        {"key": "gen_seven_ships_dusk"},
    ],
    "cold_open_02": [
        {"key": "gen_ugarit_burning"},
        {"key": "ugarit_ruins"},
    ],
    "cold_open_03": [
        {"key": "gen_mycenae_clean"},
        {"key": "gen_hattusa_clean"},
        {"key": "gen_hattusa_clean", "mg": "title_collapse"},
    ],
    "club_01": [
        {"key": "3d_mediterranean_map", "threeD": "3d_mediterranean_map"},
        {"key": "amarna_site"},
        {"key": "gen_mycenae_clean"},
    ],
    "club_02": [
        {"key": "amarna_site"},
        {"key": "3d_cuneiform_tablet", "threeD": "3d_cuneiform_tablet"},
    ],
    "club_03": [
        {"key": "gen_envoy_caravan"},
        {"key": "amarna_letter"},
        {"key": "istanbul_treaty_tablet"},
        {"key": "3d_mediterranean_map", "threeD": "3d_mediterranean_map"},
    ],
    "bronze_01": [
        {"key": "3d_bronze_ingot", "threeD": "3d_bronze_ingot"},
        {"key": "uluburun_ingots"},
        {"key": "uluburun_ship"},
    ],
    "bronze_02": [
        {"key": "gen_diver_uluburun"},
        {"key": "uluburun_ingots"},
        {"key": "uluburun_ship"},
        {"key": "3d_trade_collapse", "threeD": "3d_trade_collapse"},
    ],
    "storm_01": [
        {"key": "hittite_tablet_real"},
        {"key": "merneptah_stele"},
        {"key": "gen_hattusa_clean"},
    ],
    "storm_02": [
        {"key": "merneptah_stele"},
        {"key": "3d_sea_fleet", "threeD": "3d_sea_fleet"},
    ],
    "storm_03": [
        {"key": "gen_ugarit_burning", "map": "destruction_fires"},
        {"key": "pylos_palace"},
        {"key": "linear_b_pylos"},
        {"key": "mycenae_lion_gate"},
        {"key": "gen_hattusa_clean"},
    ],
    "sea_peoples_01": [
        {"key": "medinet_habu_temple"},
        {"key": "medinet_habu_sea_battle", "map": "sea_peoples_targets"},
        {"key": "medinet_habu_sea_battle", "mg": "sea_peoples_names"},
    ],
    "sea_peoples_02": [
        {"key": "gen_sea_peoples_oxcarts"},
        {"key": "medinet_habu_sea_battle"},
        {"key": "gen_seven_ships_dusk"},
    ],
    "sea_peoples_03": [
        {"key": "carchemish_ankara"},
        {"key": "medinet_habu_sea_battle", "map": "sea_peoples_origins"},
        {"key": "ashkelon_park"},
        {"key": "ashkelon_park", "mg": "dna_europe"},
    ],
    "perfect_storm_01": [
        {"key": "sea_of_galilee"},
        {"key": "sea_of_galilee", "mg": "rainfall_graph"},
        {"key": "gen_earthquake_smithy"},
    ],
    "perfect_storm_02": [
        {"key": "gen_earthquake_smithy", "mg": "domino_chain"},
        {"key": "3d_trade_collapse", "threeD": "3d_trade_collapse"},
        {"key": "uluburun_ship"},
    ],
    "dark_age_01": [
        {"key": "gen_mycenae_clean"},
        {"key": "linear_b_pylos"},
        {"key": "homer_bust"},
        {"key": "carchemish_ankara", "map": "fragmentation_map"},
        {"key": "medinet_habu_temple"},
    ],
    "dark_age_02": [
        {"key": "gen_earthquake_smithy"},
        {"key": "tyre_ruins"},
        {"key": "tyre_ruins", "mg": "alphabet_morph"},
        {"key": "carchemish_ankara", "map": "iron_age_map"},
    ],
    "closing_01": [
        {"key": "gen_ugarit_king_letter"},
        {"key": "gen_seven_ships_dusk"},
        {"key": "ugarit_ruins"},
        {"key": "amarna_letter", "map": "mitanni_zoom"},
        {"key": "gen_hattusa_clean"},
    ],
}


def main():
    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    wm = json.loads(WM_PATH.read_text(encoding="utf-8"))

    extra_assets = {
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
        "gen_hattusa_clean": {
            "file": "assets/images/gen_hattusa_clean.jpg",
            "url": "Original AI-generated",
            "author": "History Unfolded",
            "license": "Original AI-generated",
            "title": "Ancient Hattusa ruins on Anatolian plateau at golden hour (AI-generated)",
        },
        "gen_mycenae_clean": {
            "file": "assets/images/gen_mycenae_clean.jpg",
            "url": "Original AI-generated",
            "author": "History Unfolded",
            "license": "Original AI-generated",
            "title": "Mycenaean stone citadel at golden hour (AI-generated)",
        },
        "gen_ugarit_burning": {
            "file": "assets/images/gen_ugarit_burning.jpg",
            "url": "Original AI-generated",
            "author": "History Unfolded",
            "license": "Original AI-generated",
            "title": "Ancient Mediterranean harbor burning at dusk (AI-generated)",
        },
        "3d_mediterranean_map": {
            "file": "assets/images/gen_hattusa_clean.jpg",
            "url": "Original 3D Animation",
            "author": "History Unfolded",
            "license": "Original 3D Animation",
            "title": "3D Eastern Mediterranean Empire Map",
        },
        "3d_cuneiform_tablet": {
            "file": "assets/images/wm_amarna_letter.jpg",
            "url": "Original 3D Animation",
            "author": "History Unfolded",
            "license": "Original 3D Animation",
            "title": "3D Rotating Cuneiform Clay Tablet",
        },
        "3d_bronze_ingot": {
            "file": "assets/images/wm_uluburun_ingots.jpg",
            "url": "Original 3D Animation",
            "author": "History Unfolded",
            "license": "Original 3D Animation",
            "title": "3D Oxhide Copper Ingot & Bronze Alloy",
        },
        "3d_sea_fleet": {
            "file": "assets/images/gen_seven_ships_dusk.jpg",
            "url": "Original 3D Animation",
            "author": "History Unfolded",
            "license": "Original 3D Animation",
            "title": "3D Sea Peoples Warships on Horizon",
        },
        "3d_trade_collapse": {
            "file": "assets/images/wm_ugarit_ruins.jpg",
            "url": "Original 3D Animation",
            "author": "History Unfolded",
            "license": "Original 3D Animation",
            "title": "3D Trade Network Collapse",
        },
    }
    all_assets = {**wm, **extra_assets}

    shots = []
    sources_rows = []
    shot_csv_rows = []
    seen_sources = set()

    for beat in timeline["beats"]:
        bid = beat["id"]
        b_start = beat["startTime"]
        b_end = beat["endTime"]
        b_dur = b_end - b_start
        plan = BEAT_PLAN[bid]

        # Enforce max 10 seconds per shot (except the final 20s outro)
        is_outro_beat = bool(beat.get("outro"))
        if is_outro_beat:
            narr_dur = max(1.0, b_dur - 20.0)
            pre_items = plan[:-1]
            sub_dur = narr_dur / len(pre_items)
            for idx, item in enumerate(pre_items):
                st = round(b_start + idx * sub_dur, 3)
                en = round(b_start + (idx + 1) * sub_dur, 3)
                key = item["key"]
                asset = all_assets[key]
                shots.append({
                    "start": st, "end": en, "file": asset["file"], "beatId": bid, "key": key,
                    "mapOverlay": item.get("map", ""), "motionGraphic": item.get("mg", ""), "threeDScene": item.get("threeD", ""),
                })
                shot_csv_rows.append([fmt_ts(st), beat["section"], asset["title"], asset["url"], item.get("threeD") or item.get("map") or item.get("mg", "")])
                if key not in seen_sources:
                    seen_sources.add(key)
                    sources_rows.append([fmt_ts(st), asset["title"], asset["url"], asset["author"], asset["license"]])
            # Final 20s outro shot
            last_item = plan[-1]
            st = round(b_start + narr_dur, 3)
            en = round(b_end, 3)
            asset = all_assets[last_item["key"]]
            shots.append({
                "start": st, "end": en, "file": asset["file"], "beatId": bid, "key": last_item["key"],
                "mapOverlay": "", "motionGraphic": "", "threeDScene": "",
            })
            continue

        # Expand if any shot would exceed 10 seconds
        expanded = []
        target_dur = b_dur / len(plan)
        if target_dur > 9.8:
            for item in plan:
                expanded.append(item)
                expanded.append({"key": item["key"]})
        else:
            expanded = plan

        shot_dur = b_dur / len(expanded)
        for idx, item in enumerate(expanded):
            st = round(b_start + idx * shot_dur, 3)
            en = round(b_start + (idx + 1) * shot_dur, 3)
            key = item["key"]
            asset = all_assets[key]
            shots.append({
                "start": st, "end": en, "file": asset["file"], "beatId": bid, "key": key,
                "mapOverlay": item.get("map", ""), "motionGraphic": item.get("mg", ""), "threeDScene": item.get("threeD", ""),
            })
            shot_csv_rows.append([fmt_ts(st), beat["section"], asset["title"], asset["url"], item.get("threeD") or item.get("map") or item.get("mg", "")])
            if key not in seen_sources:
                seen_sources.add(key)
                sources_rows.append([fmt_ts(st), asset["title"], asset["url"], asset["author"], asset["license"]])

    SHOT_LIST_JSON.write_text(json.dumps(shots, indent=2), encoding="utf-8")

    with (OUTPUT_DIR / "shot_list.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "section", "planned_visual", "source", "animation"])
        w.writerows(shot_csv_rows)

    with (OUTPUT_DIR / "sources.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "description", "URL", "author", "license"])
        w.writerows(sources_rows)

    print(f"V2 Shot List built: {len(shots)} calm shots (avg {timeline['totalDuration']/len(shots):.1f}s/shot), {len(sources_rows)} sources!")


if __name__ == "__main__":
    main()

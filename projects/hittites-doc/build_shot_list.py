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


def pick_keys_for_sentence(beat_id: str, idx_in_beat: int, text: str) -> list[str]:
    t = text.lower()
    if beat_id == "hook_01":
        if "united nations" in t or "diplomats" in t:
            return ["un_headquarters"]
        if "peace agreement" in t:
            return ["istanbul_treaty_tablet"]
        return ["istanbul_treaty_tablet", "hattusa_ruins_wide"]
    if beat_id == "hook_02":
        return ["hattusa_ruins_wide", "hattusa_lion_gate"]
    if beat_id == "name_01":
        if "uriah" in t or "david" in t or "bible" in t:
            return ["uriah_painting"]
        return ["bogazkoy_hills"]
    if beat_id == "name_02":
        if "lions" in t or "walls" in t:
            return ["hattusa_lion_gate", "hattusa_yerkapi_walls"]
        return ["bogazkoy_hills", "hattusa_ruins_wide"]
    if beat_id == "name_03":
        if "sayce" in t:
            return ["archibald_sayce"]
        return ["carchemish_relief", "hattusa_kings_gate"]
    if beat_id == "archive_01":
        if "treaty" in t:
            return ["istanbul_treaty_tablet", "kadesh_karnak"]
        if "hattusa" in t or "capital" in t:
            return ["hattusa_temple_ruins", "hattusa_ruins_wide"]
        return ["hattusa_temple_ruins", "cuneiform_tablet"]
    if beat_id == "archive_02":
        if "hrozný" in t or "czech" in t:
            return ["bedrich_hrozny", "cuneiform_tablet"]
        if "watar" in t or "bread" in t:
            return ["cuneiform_tablet", "hittite_tablet_2"]
        return ["hittite_tablet_2", "hattusa_kings_gate"]
    if beat_id == "rise_01":
        if "babylon" in t:
            return ["gen_babylon_1595"]
        if "hattusili" in t or "hattusa" in t:
            return ["hattusa_yerkapi_walls", "hattite_relief_king"]
        return ["hattite_relief_king", "gen_babylon_1595"]
    if beat_id == "rise_02":
        if "telipinu" in t or "rules" in t:
            return ["cuneiform_tablet"]
        return ["hattusa_temple_ruins", "hattusa_kings_gate"]
    if beat_id == "great_king_01":
        if "suppiluliuma" in t:
            return ["hattite_relief_king"]
        if "letter" in t or "egypt" in t:
            return ["hittite_tablet_2", "kadesh_abu_simbel"]
        return ["hattusa_ruins_wide"]
    if beat_id == "great_king_02":
        if "zannanza" in t or "journey" in t or "died" in t:
            return ["orontes_river", "bogazkoy_hills"]
        if "egypt" in t or "tutankhamun" in t or "pharaoh" in t:
            return ["kadesh_abu_simbel", "kadesh_karnak"]
        return ["hittite_tablet_2", "orontes_river"]
    if beat_id == "plague_01":
        if "prayers" in t or "tablet" in t or "words" in t:
            return ["cuneiform_tablet", "hittite_tablet_2"]
        return ["hattusa_temple_ruins", "yazilikaya_reliefs"]
    if beat_id == "kadesh_01":
        if "chariots" in t or "orontes" in t or "battle" in t or "attack" in t:
            return ["gen_kadesh_chariots", "hittite_chariot_relief"]
        if "ramesses" in t or "temple walls" in t:
            return ["kadesh_abu_simbel"]
        if "kadesh" in t and "muwatalli" in t:
            return ["orontes_river", "gen_kadesh_chariots"]
        return ["hittite_chariot_relief", "kadesh_abu_simbel"]
    if beat_id == "peace_01":
        if "karnak" in t:
            return ["kadesh_karnak"]
        if "clay" in t or "hattusa" in t:
            return ["istanbul_treaty_tablet"]
        if "puduhepa" in t or "seal" in t:
            return ["hittite_stamp_seal"]
        if "princess" in t or "egypt" in t:
            return ["orontes_river", "kadesh_karnak"]
        return ["istanbul_treaty_tablet", "hittite_stamp_seal"]
    if beat_id == "peace_02":
        if "iron" in t:
            return ["ancient_iron_sword"]
        if "chariots" in t:
            return ["hittite_chariot_relief", "ancient_iron_sword"]
        return ["hittite_tablet_2", "ancient_iron_sword"]
    if beat_id == "collapse_01":
        if "drought" in t or "tree rings" in t:
            return ["cracked_earth_drought"]
        if "grain" in t or "ships" in t:
            return ["uluburun_ship"]
        if "sea peoples" in t or "raiders" in t:
            return ["medinet_habu_sea_peoples"]
        return ["cracked_earth_drought", "medinet_habu_sea_peoples"]
    if beat_id == "collapse_02":
        return ["hattusa_upper_city", "hattusa_ruins_wide"]
    if beat_id == "forgotten_01":
        if "syria" in t or "kingdoms" in t:
            return ["carchemish_relief"]
        if "boğazköy" in t or "hills" in t or "tablets" in t:
            return ["bogazkoy_hills", "cuneiform_tablet"]
        return ["carchemish_relief", "bogazkoy_hills"]
    if beat_id == "found_01":
        if "lion gate" in t or "yazılıkaya" in t:
            return ["hattusa_lion_gate", "yazilikaya_reliefs"]
        if "clay" in t or "records" in t:
            return ["cuneiform_tablet", "hattusa_ruins_wide"]
        return ["hattusa_ruins_wide", "hattusa_lion_gate"]
    if beat_id == "ending_01":
        if "istanbul" in t or "original" in t:
            return ["istanbul_treaty_tablet"]
        if "new york" in t or "copper" in t or "nations" in t:
            return ["un_headquarters"]
        return ["hattusa_lion_gate"]
    return ["hattusa_ruins_wide"]


def main():
    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    wm = json.loads(WM_PATH.read_text(encoding="utf-8"))

    ai_sources = {
        "gen_babylon_1595": {
            "file": "assets/images/gen_babylon_1595.jpg",
            "url": "Original AI Reconstruction",
            "author": "History Unfolded",
            "license": "Original AI-generated",
            "title": "Hittite chariots overlooking Babylon (1595 BCE)",
        },
        "gen_kadesh_chariots": {
            "file": "assets/images/gen_kadesh_chariots.jpg",
            "url": "Original AI Reconstruction",
            "author": "History Unfolded",
            "license": "Original AI-generated",
            "title": "Bronze Age chariot battle at Kadesh (1274 BCE)",
        },
    }
    all_assets = {**wm, **ai_sources}

    shots = []
    sources_rows = []
    shot_csv_rows = []
    seen_sources = set()

    sentences = timeline["sentences"]
    for s_idx, sent in enumerate(sentences):
        beat_id = sent["beatId"]
        s_start = sent["start"]
        # Extend end to next sentence start (or beat end for last sentence in beat)
        if s_idx + 1 < len(sentences) and sentences[s_idx + 1]["beatId"] == beat_id:
            s_end = sentences[s_idx + 1]["start"]
        else:
            beat_obj = next(b for b in timeline["beats"] if b["id"] == beat_id)
            s_end = beat_obj["endTime"]

        keys = pick_keys_for_sentence(beat_id, s_idx, sent["text"])
        dur = max(0.5, s_end - s_start)

        # Rule 2: No visual stays on screen longer than 8 seconds (except outro)
        is_outro = beat_id == "ending_01" and s_idx == len(sentences) - 1
        max_shot_sec = 7.5
        if not is_outro and dur > max_shot_sec:
            n_sub = int(dur // max_shot_sec) + 1
            sub_dur = dur / n_sub
            for k_i in range(n_sub):
                key = keys[k_i % len(keys)]
                asset = all_assets.get(key, all_assets["hattusa_ruins_wide"])
                st = round(s_start + k_i * sub_dur, 3)
                en = round(s_start + (k_i + 1) * sub_dur, 3)
                shots.append({"start": st, "end": en, "file": asset["file"], "beatId": beat_id, "key": key})
                shot_csv_rows.append([fmt_ts(st), sent["text"], asset["title"], asset["url"]])
                if key not in seen_sources:
                    seen_sources.add(key)
                    sources_rows.append([fmt_ts(st), asset["title"], asset["url"], asset["author"], asset["license"]])
        else:
            sub_dur = dur / len(keys)
            for k_i, key in enumerate(keys):
                asset = all_assets.get(key, all_assets["hattusa_ruins_wide"])
                st = round(s_start + k_i * sub_dur, 3)
                en = round(s_start + (k_i + 1) * sub_dur, 3)
                shots.append({"start": st, "end": en, "file": asset["file"], "beatId": beat_id, "key": key})
                shot_csv_rows.append([fmt_ts(st), sent["text"], asset["title"], asset["url"]])
                if key not in seen_sources:
                    seen_sources.add(key)
                    sources_rows.append([fmt_ts(st), asset["title"], asset["url"], asset["author"], asset["license"]])

    SHOT_LIST_JSON.write_text(json.dumps(shots, indent=2), encoding="utf-8")

    with (OUTPUT_DIR / "shot_list.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "sentence", "planned_visual", "source"])
        w.writerows(shot_csv_rows)

    with (OUTPUT_DIR / "sources.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "description", "URL", "author", "license"])
        w.writerows(sources_rows)

    # Generate description.txt (no emojis)
    chapters_text = (OUTPUT_DIR / "chapters.txt").read_text(encoding="utf-8").strip()
    credits_lines = []
    for ts, desc, url, author, lic in sources_rows:
        if "Original AI" in url:
            continue
        credits_lines.append(f"- {desc} by {author} ({lic}) - {url}")

    desc_text = (
        "On the wall of the United Nations headquarters hangs a copper copy of a 3,200-year-old peace treaty. "
        "One of the two empires that signed it—the Hittites of Hatti—was so completely erased from memory that "
        "two centuries ago historians doubted it ever existed.\n\n"
        "This documentary traces how the Hittite Empire rose from central Anatolia, fought Egypt at Kadesh, "
        "signed the world's earliest surviving peace treaty, collapsed around 1200 BCE, and was rediscovered "
        "beneath the hills of Bogazkoy.\n\n"
        "CHAPTERS\n"
        f"{chapters_text}\n\n"
        "IMAGE CREDITS\n"
        + "\n".join(credits_lines)
        + "\n\n#Hittites #AncientHistory #HistoryUnfolded\n"
    )
    (OUTPUT_DIR / "description.txt").write_text(desc_text, encoding="utf-8")
    print(f"Built {len(shots)} shots, {len(sources_rows)} unique sources, shot_list.csv, sources.csv, and description.txt!")


if __name__ == "__main__":
    main()

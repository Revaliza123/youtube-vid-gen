"""Build shot_list.json, sources.csv, and description.txt with visual-mix enforcement."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from .config import MAX_IMAGE_RATIO, MAX_IMAGE_SHOT_SEC, MIN_VIDEO_RATIO


def fmt_ts(sec: float) -> str:
    s = int(round(sec))
    return f"{s // 60}:{s % 60:02d}"


def build_shot_list(project_dir: Path, strict_mix: bool = False) -> dict[str, Any]:
    timeline = json.loads((project_dir / "timeline.json").read_text(encoding="utf-8"))
    media_plan = json.loads((project_dir / "media_plan.json").read_text(encoding="utf-8"))
    manifest_path = project_dir / "media_manifest.json"
    manifest: dict[str, Any] = (
        json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest_path.exists()
        else {}
    )

    output_dir = project_dir / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    beat_shots_map: dict[str, list[dict[str, Any]]] = media_plan.get("beatShots", {})
    total_dur = float(timeline["totalDuration"])
    beats = timeline["beats"]

    shots: list[dict[str, Any]] = []
    sources_rows: list[dict[str, str]] = []
    seen_credit_urls: set[str] = set()
    credit_lines: list[str] = []

    for b_idx, beat in enumerate(beats):
        beat_id = beat["id"]
        start_t = 0.0 if b_idx == 0 else float(beat["startTime"])
        end_t = (
            float(beats[b_idx + 1]["startTime"])
            if b_idx + 1 < len(beats)
            else total_dur
        )
        span = max(0.5, end_t - start_t)
        planned = beat_shots_map.get(beat_id, [])

        if not planned:
            # Graceful fallback to a clean 3D tactical map if no shot was planned for this beat
            planned = [
                {
                    "key": f"3d_auto_{beat_id}",
                    "mediaType": "3d",
                    "threeDScene": "3d_tactical_map",
                    "threeDProps": {
                        "eraLabel": beat.get("caption", ""),
                        "title": beat.get("section", timeline["title"]),
                    },
                }
            ]

        n = len(planned)
        seg = span / n
        for i, item in enumerate(planned):
            s0 = round(start_t + i * seg, 3)
            s1 = round(end_t if i == n - 1 else start_t + (i + 1) * seg, 3)
            key = item["key"]
            m_type = item.get("mediaType")
            asset = manifest.get(key)

            # Resolve mediaType automatically from manifest or 3D spec
            if not m_type:
                if item.get("threeDScene"):
                    m_type = "3d"
                elif asset:
                    m_type = asset.get("mediaType", "image")
                else:
                    m_type = "3d"

            # If a planned video failed to download, gracefully fall back to smooth 3D animation
            if m_type in ("video", "image") and not asset:
                m_type = "3d"
                item = {
                    **item,
                    "threeDScene": item.get("threeDScene", "3d_tactical_map"),
                    "threeDProps": item.get(
                        "threeDProps",
                        {
                            "eraLabel": beat.get("caption", ""),
                            "title": beat.get("section", key),
                        },
                    ),
                }

            shot_entry: dict[str, Any] = {
                "start": s0,
                "end": s1,
                "mediaType": m_type,
                "beatId": beat_id,
                "key": key,
            }
            if item.get("subjectCaption"):
                shot_entry["subjectCaption"] = item["subjectCaption"]
            if item.get("grade"):
                shot_entry["grade"] = item["grade"]

            if m_type == "3d":
                shot_entry["threeDScene"] = item.get("threeDScene", "3d_tactical_map")
                shot_entry["threeDProps"] = item.get("threeDProps", {})
                sources_rows.append(
                    {
                        "timestamp": fmt_ts(s0),
                        "description": f"3D Animation: {shot_entry['threeDScene']} ({key})",
                        "URL": "Original 3D WebGL Animation",
                        "author": "History Unfolded",
                        "license": "Original",
                    }
                )
            else:
                shot_entry["file"] = asset["file"]
                if m_type == "video":
                    shot_entry["videoStartSec"] = float(item.get("videoStartSec", 0.0))
                    shot_entry["playbackRate"] = float(item.get("playbackRate", 1.0))
                sources_rows.append(
                    {
                        "timestamp": fmt_ts(s0),
                        "description": asset.get("title", key),
                        "URL": asset.get("url", ""),
                        "author": asset.get("author", "Unknown"),
                        "license": asset.get("license", "CC / Public Domain"),
                    }
                )
                url = asset.get("url", "")
                if url and url not in seen_credit_urls and not url.startswith("Original"):
                    seen_credit_urls.add(url)
                    credit_lines.append(
                        f"- {asset.get('title', key)} by {asset.get('author', 'Contributor')} "
                        f"({asset.get('license', 'CC / PD')}): {url}"
                    )

            shots.append(shot_entry)

    # Compute Visual Mix Audit
    dur_by_type = {"video": 0.0, "3d": 0.0, "image": 0.0}
    long_image_shots = []
    for sh in shots:
        d = max(0.0, sh["end"] - sh["start"])
        dur_by_type[sh["mediaType"]] = dur_by_type.get(sh["mediaType"], 0.0) + d
        if sh["mediaType"] == "image" and d > MAX_IMAGE_SHOT_SEC + 0.5:
            long_image_shots.append((fmt_ts(sh["start"]), sh["key"], round(d, 1)))

    total_shot_dur = max(sum(dur_by_type.values()), 0.001)
    ratios = {k: round(v / total_shot_dur, 3) for k, v in dur_by_type.items()}

    (project_dir / "shot_list.json").write_text(json.dumps(shots, indent=2), encoding="utf-8")

    with (output_dir / "sources.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["timestamp", "description", "URL", "author", "license"]
        )
        writer.writeheader()
        writer.writerows(sources_rows)

    # Build YouTube description.txt
    chapters_path = output_dir / "chapters.txt"
    chapters_txt = (
        chapters_path.read_text(encoding="utf-8").strip() if chapters_path.exists() else ""
    )
    desc_parts = [
        timeline["title"],
        "",
        "Chapters:",
        chapters_txt,
        "",
        "Visual and archival footage credits:",
        "\n".join(credit_lines) if credit_lines else "- Original 3D animations by History Unfolded",
        "",
        "#HistoryUnfolded #HistoryDocumentary #HistoricalArchive",
    ]
    (output_dir / "description.txt").write_text("\n".join(desc_parts), encoding="utf-8")

    summary = {
        "totalShots": len(shots),
        "videoRatio": ratios["video"],
        "threeDRatio": ratios["3d"],
        "imageRatio": ratios["image"],
        "longImageShots": long_image_shots,
    }
    print(
        f"Shot list built: {len(shots)} shots | "
        f"Video: {ratios['video']*100:.1f}% | "
        f"3D: {ratios['3d']*100:.1f}% | "
        f"Still Images: {ratios['image']*100:.1f}%"
    )
    if long_image_shots:
        print(f"  [WARN] {len(long_image_shots)} still-image shots exceed {MAX_IMAGE_SHOT_SEC}s: {long_image_shots[:5]}")
    if ratios["video"] < MIN_VIDEO_RATIO:
        msg = (
            f"Visual mix warning: documentary video ratio is {ratios['video']*100:.1f}% "
            f"(target >= {MIN_VIDEO_RATIO*100:.0f}%). Add more video footage clips."
        )
        if strict_mix:
            raise ValueError(msg)
        print(f"  [WARN] {msg}")
    if ratios["image"] > MAX_IMAGE_RATIO:
        msg = (
            f"Visual mix warning: still-image ratio is {ratios['image']*100:.1f}% "
            f"(max <= {MAX_IMAGE_RATIO*100:.0f}%). Replace still images with video or 3D."
        )
        if strict_mix:
            raise ValueError(msg)
        print(f"  [WARN] {msg}")

    return summary

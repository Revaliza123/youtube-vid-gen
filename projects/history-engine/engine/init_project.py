"""Scaffold a new History Unfolded documentary episode project."""

from __future__ import annotations

import json
from pathlib import Path


def init_project(
    project_dir: Path,
    title: str,
    language: str = "en",
    grade: str = "archival_warm",
    mood: str = "maritime_epic",
) -> None:
    project_dir.mkdir(parents=True, exist_ok=True)
    for sub in ("assets/videos", "assets/images", "assets/narration", "assets/audio", "output"):
        (project_dir / sub).mkdir(parents=True, exist_ok=True)

    project_cfg = {
        "slug": project_dir.name,
        "title": title,
        "channel": "History Unfolded",
        "language": language,
        "grade": grade,
        "musicMood": mood,
        "targetDurationMin": [8, 25],
    }
    cfg_path = project_dir / "project.json"
    if not cfg_path.exists():
        cfg_path.write_text(json.dumps(project_cfg, indent=2), encoding="utf-8")

    beats_path = project_dir / "script_beats.json"
    if not beats_path.exists():
        sample_beats = {
            "title": title,
            "channel": "History Unfolded",
            "language": language,
            "grade": grade,
            "beats": [
                {
                    "id": "hook_01",
                    "section": "Opening Hook",
                    "caption": "Opening Era / Location",
                    "pauseAfter": 0.9,
                    "swell": True,
                    "text": "Replace this with a compelling 8 to 25 minute historical documentary script (~1,200 to 3,400 words total).",
                }
            ],
        }
        beats_path.write_text(json.dumps(sample_beats, indent=2), encoding="utf-8")

    media_plan_path = project_dir / "media_plan.json"
    if not media_plan_path.exists():
        sample_plan = {
            "assets": {
                "vid_example_warship": {
                    "mediaType": "video",
                    "query": "naval warship ocean documentary",
                    "sources": ["wikimedia_video", "internet_archive", "pexels", "pixabay"],
                    "clipDurationSec": 12,
                    "startOffsetSec": 5,
                    "description": "Naval warship cruising at sea",
                },
                "img_example_portrait": {
                    "mediaType": "image",
                    "query": "historical admiral portrait",
                    "description": "Verified historical portrait",
                },
            },
            "beatShots": {
                "hook_01": [
                    {"key": "vid_example_warship", "mediaType": "video"},
                    {
                        "key": "3d_intro_map",
                        "mediaType": "3d",
                        "threeDScene": "3d_tactical_map",
                        "threeDProps": {
                            "eraLabel": "1945 - PRESENT",
                            "title": "Strategic Maritime Theater",
                            "subtitle": "Key naval bases and sea lanes",
                            "oceanTheme": True,
                        },
                    },
                ]
            },
        }
        media_plan_path.write_text(json.dumps(sample_plan, indent=2), encoding="utf-8")

    print(f"Initialized History Unfolded project at: {project_dir}")

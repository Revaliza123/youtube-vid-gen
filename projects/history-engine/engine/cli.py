"""Unified CLI for the History Unfolded Long-Form Documentary Engine (8-25 min)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Support running directly as `python projects/history-engine/engine/cli.py ...`
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from engine.build_shot_list import build_shot_list
    from engine.fetch_media import fetch_project_media
    from engine.generate_music import generate_music_and_mix
    from engine.generate_narration import generate_narration
    from engine.init_project import init_project
    from engine.quality_check import run_quality_check
    from engine.render_video import render_project
else:
    from .build_shot_list import build_shot_list
    from .fetch_media import fetch_project_media
    from .generate_music import generate_music_and_mix
    from .generate_narration import generate_narration
    from .init_project import init_project
    from .quality_check import run_quality_check
    from .render_video import render_project


def main() -> None:
    parser = argparse.ArgumentParser(
        description="History Unfolded Documentary Engine CLI (8-25 min YouTube videos)"
    )
    parser.add_argument(
        "command",
        choices=["init", "narration", "fetch", "shotlist", "music", "render", "qc", "all", "epic-build", "epic-fetch", "epic-render"],
        help="Pipeline stage to execute",
    )
    parser.add_argument("--project", required=True, help="Path to episode project directory")
    parser.add_argument("--title", default="Untitled History Unfolded Documentary")
    parser.add_argument("--lang", default="en", choices=["en", "id"])
    parser.add_argument(
        "--grade",
        default="archival_warm",
        choices=["archival_warm", "naval_steel", "sepia_classic", "neutral_cinematic"],
    )
    parser.add_argument(
        "--mood",
        default="maritime_epic",
        choices=["maritime_epic", "ancient_mediterranean", "archival_tension"],
    )
    parser.add_argument("--frames", default=None, help="Optional Remotion frame range e.g. 0-180")
    parser.add_argument("--concurrency", type=int, default=2)
    parser.add_argument("--scale", type=float, default=1.0, help="epic-render: 0.5 renders a quick 960x540 check")
    parser.add_argument("--no-narration", action="store_true", help="epic-render: music only (narration not downloaded)")
    parser.add_argument("--burn-subtitles", action="store_true", help="epic-build/epic-render: draw subtitles into the picture")
    parser.add_argument(
        "--allow-short",
        action="store_true",
        help="Bypass 8-minute minimum check (ONLY for smoke tests / previews)",
    )
    parser.add_argument(
        "--strict-mix",
        action="store_true",
        help="Fail shotlist build if video ratio < 55% or image ratio > 25%",
    )

    args = parser.parse_args()
    project_dir = Path(args.project).resolve()

    if args.command.startswith("epic-"):
        import importlib

        pkg = __package__ or "engine"
        build_epic = importlib.import_module(f"{pkg}.build_epic").build_epic
        fetch_artefacts = importlib.import_module(f"{pkg}.fetch_artefacts").fetch_artefacts
        render_epic = importlib.import_module(f"{pkg}.render_epic").render_epic

        if args.command == "epic-build":
            build_epic(project_dir / "epic", project_dir.name.removesuffix("-doc"), show_subtitles=args.burn_subtitles)
        elif args.command == "epic-fetch":
            fetch_artefacts(project_dir / "epic")
        else:
            render_epic(project_dir, scale=args.scale, frames=args.frames, concurrency=args.concurrency,
                        narration=not args.no_narration, subtitles_burned=args.burn_subtitles)
        return
    if args.command == "init":
        init_project(project_dir, title=args.title, language=args.lang, grade=args.grade, mood=args.mood)
    elif args.command == "narration":
        generate_narration(project_dir, allow_short=args.allow_short, include_outro=not args.allow_short)
    elif args.command == "fetch":
        fetch_project_media(project_dir)
    elif args.command == "shotlist":
        build_shot_list(project_dir, strict_mix=args.strict_mix)
    elif args.command == "music":
        generate_music_and_mix(project_dir, mood=args.mood)
    elif args.command == "render":
        render_project(project_dir, frames=args.frames, concurrency=args.concurrency)
    elif args.command == "qc":
        report = run_quality_check(project_dir, allow_short=args.allow_short)
        if not report["passed"]:
            sys.exit(1)
    elif args.command == "all":
        generate_narration(project_dir, allow_short=args.allow_short, include_outro=not args.allow_short)
        fetch_project_media(project_dir)
        build_shot_list(project_dir, strict_mix=args.strict_mix)
        generate_music_and_mix(project_dir, mood=args.mood)
        render_project(project_dir, frames=args.frames, concurrency=args.concurrency)
        report = run_quality_check(project_dir, allow_short=args.allow_short)
        if not report["passed"]:
            sys.exit(1)


if __name__ == "__main__":
    main()

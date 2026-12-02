#!/usr/bin/env python3
"""Turn the v2 output matrix into exact render/GIF tasks and estimated points. Stdlib only."""
import argparse
import json
from pathlib import Path
import sys

OPTIONS = {
    "zh": {
        "verticalPreview": ("preview-vertical-zh.mp4", 250),
        "verticalPreviewGif": ("preview-vertical-zh.gif", 0, "verticalPreview"),
        "mainHorizontal": ("main-horizontal-zh.mp4", 1200),
        "mainVertical": ("main-vertical-zh.mp4", 900),
    },
    "en": {
        "horizontalPreview": ("preview-horizontal-en.mp4", 250),
        "horizontalPreviewGif": ("preview-horizontal-en.gif", 0, "horizontalPreview"),
        "mainHorizontal": ("main-horizontal-en.mp4", 800),
        "mainVertical": ("main-vertical-en.mp4", 650),
    },
}


def build_plan(brief: dict, language: str) -> dict:
    if language not in OPTIONS:
        raise ValueError("language must be zh or en")
    selected = brief.get("requestedOutputs", {}).get(language)
    if not isinstance(selected, dict):
        raise ValueError(f"requestedOutputs.{language} must be an object")
    tasks = []
    files = []
    points = 0
    for name, definition in OPTIONS[language].items():
        enabled = selected.get(name, False)
        if not isinstance(enabled, bool):
            raise ValueError(f"requestedOutputs.{language}.{name} must be boolean")
        if not enabled:
            continue
        filename = definition[0]
        points += definition[1]
        gif_source = definition[2] if len(definition) > 2 else None
        if gif_source and not selected.get(gif_source, False):
            raise ValueError(f"{name} requires {gif_source}")
        task = {
            "type": "ffmpeg-gif" if filename.endswith(".gif") else "remotion-mp4",
            "output": filename,
        }
        if gif_source:
            task["source"] = OPTIONS[language][gif_source][0]
        tasks.append(task)
        files.append(filename)
    return {"language": language, "tasks": tasks, "files": files, "estimatedPoints": points}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brief", required=True)
    parser.add_argument("--language", choices=("zh", "en"), required=True)
    parser.add_argument("--output")
    args = parser.parse_args()
    try:
        brief = json.loads(Path(args.brief).read_text(encoding="utf-8"))
        plan = build_plan(brief, args.language)
        text = json.dumps(plan, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            Path(args.output).write_text(text, encoding="utf-8")
        print(text, end="")
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

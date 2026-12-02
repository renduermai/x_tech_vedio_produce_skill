#!/usr/bin/env python3
"""OCR cache validation and translation invariance checks. Stdlib + local ffmpeg/ffprobe."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


def probe(path: Path) -> dict:
    command = [
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration,size:stream=codec_name,codec_type,width,height,r_frame_rate,nb_frames,channels,duration",
        "-of", "json", str(path),
    ]
    try:
        result = subprocess.run(command, check=True, capture_output=True, text=True, encoding="utf-8")
        return json.loads(result.stdout)
    except FileNotFoundError as exc:
        raise RuntimeError("ffprobe is not installed or not on PATH") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(exc.stderr.strip() or "ffprobe failed") from exc


def cache_key(video: Path, cache_root: Path) -> int:
    if not video.is_file():
        raise RuntimeError(f"Video not found: {video}")
    digest = hashlib.sha256()
    with video.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    key = digest.hexdigest()
    target = cache_root / key
    target.mkdir(parents=True, exist_ok=True)
    ocr = target / "ocr.json"
    cache_hit = False
    cache_state = "missing"
    if ocr.exists():
        try:
            cached = json.loads(ocr.read_text(encoding="utf-8"))
            if not isinstance(cached, dict):
                cache_state = "invalid"
                cached = {}
            else:
                cache_state = cached.get("status", "unknown")
            items = cached.get("textItems")
            valid_items = isinstance(items, list) and all(
                isinstance(item, dict)
                and isinstance(item.get("frame"), int)
                and isinstance(item.get("timeSeconds"), (int, float))
                and isinstance(item.get("text"), str)
                and isinstance(item.get("confidence"), (int, float))
                and isinstance(item.get("bbox"), dict)
                and all(isinstance(item["bbox"].get(name), (int, float)) for name in ("x", "y", "width", "height"))
                for item in items
            )
            cache_hit = (
                cached.get("sourceSha256") == key
                and cached.get("status") == "complete"
                and valid_items
            )
            if cached and not valid_items:
                cache_state = "invalid"
        except (json.JSONDecodeError, OSError):
            cache_state = "invalid"
    else:
        cache_state = "pending"
        temporary = ocr.with_suffix(".tmp")
        temporary.write_text(json.dumps({
            "schemaVersion": 1,
            "sourceSha256": key,
            "sourceName": video.name,
            "status": "pending",
            "frames": [],
            "textItems": [],
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(ocr)
    print(json.dumps({
        "cacheKey": key,
        "cacheHit": cache_hit,
        "cacheState": cache_state,
        "ocrPath": str(ocr),
    }, ensure_ascii=False))
    return 0


def audio_hash(path: Path, index: int) -> str:
    command = ["ffmpeg", "-v", "error", "-i", str(path), "-map", f"0:a:{index}", "-f", "hash", "-hash", "sha256", "-"]
    result = subprocess.run(command, check=True, capture_output=True, text=True, encoding="utf-8")
    return result.stdout.strip()


def masked_ssim(video: Path, reference: Path, regions_path: Path) -> float:
    data = json.loads(regions_path.read_text(encoding="utf-8"))
    boxes = data.get("boxes") if isinstance(data, dict) else data
    if not isinstance(boxes, list) or not boxes:
        raise RuntimeError("Text regions JSON must contain a non-empty boxes array")
    filters = []
    for box in boxes:
        filters.append(
            f"drawbox=x={int(box['x'])}:y={int(box['y'])}:w={int(box['width'])}:h={int(box['height'])}:color=black:t=fill"
        )
    mask = ",".join(filters)
    graph = (
        f"[0:v]setpts=PTS-STARTPTS,{mask}[translated];"
        f"[1:v]setpts=PTS-STARTPTS,{mask}[reference];"
        "[translated][reference]ssim"
    )
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(video), "-i", str(reference), "-filter_complex", graph, "-an", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    match = re.search(r"\bAll:([0-9.]+)", result.stderr)
    if result.returncode != 0 or not match:
        raise RuntimeError("Masked SSIM failed: " + result.stderr[-1000:])
    return float(match.group(1))


def verify(args: argparse.Namespace) -> int:
    path = Path(args.video).resolve()
    if not path.is_file():
        raise RuntimeError(f"Video not found: {path}")
    report = probe(path)
    stream = next((item for item in report.get("streams", []) if item.get("codec_type") == "video"), None)
    if not stream:
        raise RuntimeError("No video stream found")
    actual = {
        "codec": stream.get("codec_name"),
        "width": stream.get("width"),
        "height": stream.get("height"),
        "fps": stream.get("r_frame_rate"),
        "frames": stream.get("nb_frames"),
        "duration": float(report["format"]["duration"]),
        "size": int(report["format"]["size"]),
    }
    failures = []
    warnings = []
    for name, expected in (("width", args.width), ("height", args.height), ("codec", args.codec)):
        if expected is not None and actual[name] != expected:
            failures.append(f"{name}: expected {expected}, got {actual[name]}")
    if args.fps is not None:
        numerator, denominator = map(float, actual["fps"].split("/"))
        fps = numerator / denominator
        if abs(fps - args.fps) > 0.01:
            failures.append(f"fps: expected {args.fps}, got {fps}")
    if args.duration is not None and abs(actual["duration"] - args.duration) > 0.05:
        failures.append(f"duration: expected {args.duration}, got {actual['duration']}")
    masked_score = None
    if args.reference:
        reference_path = Path(args.reference).resolve()
        reference_report = probe(reference_path)
        reference_stream = next(item for item in reference_report["streams"] if item.get("codec_type") == "video")
        reference_duration = float(reference_report["format"]["duration"])
        if abs(reference_duration - actual["duration"]) > 0.05:
            failures.append(f"duration differs from reference: {reference_duration} vs {actual['duration']}")
        reference_frames = reference_stream.get("nb_frames")
        if reference_frames and actual["frames"] and reference_frames != actual["frames"]:
            failures.append(f"frames differ from reference: {reference_frames} vs {actual['frames']}")
        for name in ("codec_name", "width", "height", "r_frame_rate"):
            if stream.get(name) != reference_stream.get(name):
                failures.append(f"{name} differs from reference: {reference_stream.get(name)} vs {stream.get(name)}")
        actual_audio = [s for s in report["streams"] if s.get("codec_type") == "audio"]
        reference_audio = [s for s in reference_report["streams"] if s.get("codec_type") == "audio"]
        if len(actual_audio) != len(reference_audio):
            failures.append("audio stream count differs from reference")
        else:
            for index, (output_audio, source_audio) in enumerate(zip(actual_audio, reference_audio)):
                for name in ("codec_name", "channels"):
                    if output_audio.get(name) != source_audio.get(name):
                        failures.append(f"audio {index} {name} differs from reference")
                if audio_hash(path, index) != audio_hash(reference_path, index):
                    failures.append(f"audio {index} content differs from reference")
        if args.text_regions:
            masked_score = masked_ssim(path, reference_path, Path(args.text_regions).resolve())
            if masked_score < args.min_ssim:
                failures.append(f"masked non-text SSIM below threshold: {masked_score} < {args.min_ssim}")
        else:
            message = "Non-text invariance not proven without text-region masks"
            warnings.append(message)
            if args.require_nontext_check:
                failures.append(message)
    print(json.dumps({
        "file": str(path),
        "actual": actual,
        "maskedNonTextSsim": masked_score,
        "warnings": warnings,
        "failures": failures,
    }, ensure_ascii=False, indent=2))
    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    cache = sub.add_parser("cache-key", help="Reuse only complete, hash-matching OCR results")
    cache.add_argument("video")
    cache.add_argument("--cache-root", default=".agent-video-cache")
    check = sub.add_parser("verify", help="Verify specifications, audio and non-text invariance")
    check.add_argument("video")
    check.add_argument("--width", type=int)
    check.add_argument("--height", type=int)
    check.add_argument("--fps", type=float)
    check.add_argument("--duration", type=float)
    check.add_argument("--codec", default="h264")
    check.add_argument("--reference")
    check.add_argument("--text-regions", help="JSON file containing boxes to mask before SSIM comparison")
    check.add_argument("--min-ssim", type=float, default=0.97)
    check.add_argument("--require-nontext-check", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "cache-key":
            return cache_key(Path(args.video).resolve(), Path(args.cache_root).resolve())
        return verify(args)
    except (RuntimeError, KeyError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

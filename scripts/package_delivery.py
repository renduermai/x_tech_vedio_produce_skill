#!/usr/bin/env python3
"""Safe, deterministic ZIP packaging for final deliverables. Stdlib only."""
import argparse
from pathlib import Path, PurePosixPath
import sys
import zipfile

EXCLUDED_PARTS = {"node_modules", ".git", "__pycache__", ".remotion"}
SENSITIVE_NAMES = ("credential", "secret", "access_token", "auth_token", "api_token")


def is_sensitive(path: Path) -> bool:
    lower = path.name.lower()
    return lower == ".env" or lower.startswith(".env.") or lower.endswith((".pem", ".key")) or any(part in lower for part in SENSITIVE_NAMES)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", help="Files to include")
    parser.add_argument("--root", default=".", help="Project root used for ZIP-relative paths")
    parser.add_argument("--output", required=True, help="Destination ZIP")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    output = Path(args.output).resolve()
    files = []
    errors = []
    for raw in args.paths:
        path = Path(raw).resolve()
        try:
            relative = path.relative_to(root)
        except ValueError:
            errors.append(f"Outside root: {path}")
            continue
        if not path.is_file():
            errors.append(f"Not a file: {path}")
            continue
        if any(part in EXCLUDED_PARTS for part in relative.parts) or is_sensitive(path):
            errors.append(f"Excluded by safety policy: {path}")
            continue
        if path == output:
            continue
        files.append((path, PurePosixPath(relative.as_posix())))
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    if not files:
        print("No deliverable files supplied.", file=sys.stderr)
        return 1
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path, relative in files:
            archive.write(path, str(relative))
    with zipfile.ZipFile(output) as archive:
        bad = archive.testzip()
        if bad:
            print(f"Corrupt ZIP entry: {bad}", file=sys.stderr)
            return 1
        for name in archive.namelist():
            if name.startswith("/") or ".." in PurePosixPath(name).parts:
                print(f"Unsafe ZIP entry: {name}", file=sys.stderr)
                return 1
    print(f"Created {output} with {len(files)} files ({output.stat().st_size} bytes).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

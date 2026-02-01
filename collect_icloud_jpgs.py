#!/usr/bin/env python3
"""
Collect all JPG/JPEG files from any "iCloud Photos" directories under a root
and copy them into a single dated folder.

Default root: parent of this script's directory.
"""

from __future__ import annotations

import argparse
import datetime as dt
import shutil
import zipfile
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Find all 'iCloud Photos' folders under a root and copy JPG/JPEG files "
            "into one dated output folder."
        )
    )
    default_root = Path(__file__).resolve().parent.parent
    parser.add_argument(
        "--root",
        type=Path,
        default=default_root,
        help=f"Root directory to search (default: {default_root})",
    )
    parser.add_argument(
        "--output-base",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Base directory where the dated output folder will be created.",
    )
    parser.add_argument(
        "--move",
        action="store_true",
        help="Move files instead of copying.",
    )
    return parser.parse_args()


def is_jpg(path: Path) -> bool:
    return path.suffix.lower() in {".jpg", ".jpeg"}


def unique_target_path(dest_dir: Path, src: Path) -> Path:
    """Return a non-colliding destination path."""
    candidate = dest_dir / src.name
    if not candidate.exists():
        return candidate
    stem = src.stem
    suffix = src.suffix
    counter = 1
    while True:
        candidate = dest_dir / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def is_icloud_zip(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() == ".zip" and path.stem.lower().startswith("icloud")


def extract_zip(zip_path: Path) -> Path | None:
    """Extract zip to a folder named after the zip (same directory)."""
    target_dir = zip_path.with_suffix("")
    if target_dir.exists():
        return None
    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(target_dir)
        return target_dir
    except zipfile.BadZipFile:
        print(f"Bad zip file, skipped: {zip_path}")
        return None


def main() -> int:
    args = parse_args()
    root = args.root.expanduser().resolve()
    output_base = args.output_base.expanduser().resolve()

    if not root.exists() or not root.is_dir():
        print(f"Root directory does not exist: {root}")
        return 1

    timestamp = dt.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    dest_dir = output_base / f"icloud_photos_jpgs_{timestamp}"
    dest_dir.mkdir(parents=True, exist_ok=True)

    extracted = 0
    for zip_path in root.rglob("*.zip"):
        if not is_icloud_zip(zip_path):
            continue
        if extract_zip(zip_path):
            extracted += 1

    icloud_dirs = [p for p in root.rglob("iCloud Photos") if p.is_dir()]
    if not icloud_dirs:
        print(f"No 'iCloud Photos' folders found under: {root}")
        if extracted:
            print(f"Extracted {extracted} iCloud zip(s).")
        print(f"Empty output folder created at: {dest_dir}")
        return 0

    total = 0
    for icloud_dir in icloud_dirs:
        for file_path in icloud_dir.rglob("*"):
            if not file_path.is_file() or not is_jpg(file_path):
                continue
            target = unique_target_path(dest_dir, file_path)
            if args.move:
                shutil.move(str(file_path), str(target))
            else:
                shutil.copy2(str(file_path), str(target))
            total += 1

    print(f"Found {len(icloud_dirs)} 'iCloud Photos' folder(s).")
    if extracted:
        print(f"Extracted {extracted} iCloud zip(s).")
    print(f"Copied {total} JPG/JPEG file(s) to: {dest_dir}")
    if args.move:
        print("Mode: move")
    else:
        print("Mode: copy")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

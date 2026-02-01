# iCloud JPG Collector

A small Python utility that:
1. Extracts any `icloud*.zip` archives found under a chosen root.
2. Finds all **“iCloud Photos”** folders.
3. Copies (or moves) all JPG/JPEG files into a single dated output folder.

## Why this exists
To quickly consolidate photos scattered across multiple iCloud exports into one place, while keeping the originals intact.

## How it works
- Scans the root directory recursively.
- If it finds ZIP files named like `icloud*.zip`, it extracts them next to the ZIP file (only once).
- Then it searches for directories named **“iCloud Photos”**.
- All `.jpg` / `.jpeg` files are copied into a single folder named like:
  `icloud_photos_jpgs_YYYY-MM-DD_HH-MM-SS`

## Usage
From the script directory:

```bash
python3 collect_icloud_jpgs.py
```

### Options
- `--root` — where to search (default: parent of the script directory)
- `--output-base` — where to create the dated output folder (default: script directory)
- `--move` — move files instead of copying

### Example
```bash
python3 collect_icloud_jpgs.py --root ~/Downloads --output-base ~/Pictures --move
```

## Notes
- If two files have the same name, the script will append `_1`, `_2`, etc.
- ZIP extraction is skipped if the target folder already exists.
- If no “iCloud Photos” folders are found, an empty output folder is still created.

## Requirements
- Python 3.8+

## License
MIT

"""Create a read-only file inventory with exact-duplicate detection."""
from __future__ import annotations
import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path
import os

def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def inventory(root: Path, exclude: Path | None = None) -> list[dict]:
    if not root.is_dir():
        raise ValueError("Root must be an existing directory")
    root = root.resolve()
    excluded = exclude.resolve() if exclude else None
    rows = []
    for directory, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and not (Path(directory) / d).is_symlink())
        for name in sorted(files):
            path = Path(directory) / name
            if name.startswith(".") or path.is_symlink() or not path.is_file() or path.resolve() == excluded:
                continue
            rows.append({"path": path.relative_to(root).as_posix(), "bytes": path.stat().st_size, "sha256": digest(path)})
    counts = Counter(row["sha256"] for row in rows)
    for row in rows:
        row["duplicate"] = counts[row["sha256"]] > 1
    return rows

def write_report(rows: list[dict], output: Path) -> None:
    # Exclusive creation prevents accidentally overwriting an existing asset.
    with output.open("x", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["path", "bytes", "sha256", "duplicate"])
        writer.writeheader()
        writer.writerows(rows)

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    try:
        rows = inventory(args.root, args.output)
        write_report(rows, args.output)
    except (OSError, ValueError) as e:
        p.exit(2, f"Error: {e}\n")
    print(f"Scanned {len(rows)} files; {sum(r['duplicate'] for r in rows)} belong to duplicate groups.")

if __name__ == "__main__": main()

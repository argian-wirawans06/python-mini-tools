"""Mini tools: small, dependency-free file utilities.

Usage:
  python tools.py rename <folder> <prefix>     # rename files to prefix-001.ext, ...
  python tools.py dedupe <folder>              # list duplicate files by content hash
  python tools.py tree <folder>                # print a folder tree with file sizes
"""
import hashlib
import sys
from pathlib import Path


def rename(folder: str, prefix: str) -> None:
    files = sorted(p for p in Path(folder).iterdir() if p.is_file())
    for i, f in enumerate(files, 1):
        target = f.with_name(f"{prefix}-{i:03d}{f.suffix}")
        if target != f:
            f.rename(target)
            print(f"{f.name} -> {target.name}")


def _digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def dedupe(folder: str) -> None:
    seen: dict[str, Path] = {}
    for p in sorted(Path(folder).rglob("*")):
        if p.is_file():
            d = _digest(p)
            if d in seen:
                print(f"duplicate: {p}  ==  {seen[d]}")
            else:
                seen[d] = p


def tree(folder: str, prefix: str = "") -> None:
    entries = sorted(Path(folder).iterdir(), key=lambda p: (p.is_file(), p.name))
    for e in entries:
        if e.is_dir():
            print(f"{prefix}{e.name}/")
            tree(str(e), prefix + "  ")
        else:
            print(f"{prefix}{e.name}  ({e.stat().st_size} bytes)")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "rename":
        rename(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 3 and sys.argv[1] == "dedupe":
        dedupe(sys.argv[2])
    elif len(sys.argv) >= 3 and sys.argv[1] == "tree":
        tree(sys.argv[2])
    else:
        print(__doc__)

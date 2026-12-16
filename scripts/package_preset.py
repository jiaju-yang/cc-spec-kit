"""Build a distributable preset from the preset and authoritative principles."""

import argparse
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRESET = ROOT / "preset"
PRINCIPLES = ROOT / "principles"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    output = parser.add_mutually_exclusive_group(required=True)
    output.add_argument("--dir", type=Path, help="new directory for a development install")
    output.add_argument("--zip", type=Path, help="new ZIP archive for distribution")
    args = parser.parse_args()

    for name in ("cc-architecture.md", "engineering-quality.md", "ai-development.md"):
        if not (PRINCIPLES / name).is_file():
            parser.error(f"missing principle file: {PRINCIPLES / name}")
    if (PRESET / "principles").exists():
        parser.error("preset/principles must not duplicate the authoritative principles")

    destination = (args.dir or args.zip).resolve()
    if any(destination == source or source in destination.parents
           for source in (PRESET, PRINCIPLES)):
        parser.error("output must be outside the preset and principles directories")
    if args.dir:
        shutil.copytree(PRESET, destination, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        shutil.copytree(PRINCIPLES, destination / "principles")
    else:
        with zipfile.ZipFile(destination, "x", compression=zipfile.ZIP_DEFLATED) as archive:
            for source, prefix in ((PRESET, Path("preset")), (PRINCIPLES, Path("preset/principles"))):
                for path in sorted(source.rglob("*")):
                    if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
                        archive.write(path, prefix / path.relative_to(source))


if __name__ == "__main__":
    main()

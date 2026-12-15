"""Build the self-contained cc-spec-kit ZIP using Specify's bundle packager."""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        stage = Path(temp)
        for name in ("README.md", "bundle.yml"):
            shutil.copyfile(ROOT / name, stage / name)
        shutil.copyfile(ROOT / "scripts/install_bundle.py", stage / "__main__.py")
        for name in ("extension", "workflow"):
            shutil.copytree(ROOT / name, stage / name,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
        subprocess.run([sys.executable, ROOT / "scripts/package_preset.py",
                        "--dir", stage / "preset"], check=True)
        subprocess.run(["specify", "bundle", "build", "--path", stage,
                        "--output", args.output.resolve()], check=True)


if __name__ == "__main__":
    main()

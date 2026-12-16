"""Preview incremental IDs for adjudicated gaps; never write feature artifacts."""

import argparse
import json
from pathlib import Path
import re
import sys


WORK = {
    "defect": "Implementation correction",
    "tests": "Missing automated tests",
    "contract": "Contract verification",
    "integration": "Integration verification",
    "migration": "Migration and recovery verification",
    "deployment": "Deployment verification",
    "evidence": "Acceptance evidence",
    "architecture": "Architecture reconciliation",
}


def history(path, pattern):
    if path.is_symlink():
        raise ValueError("refusing linked artifact")
    rows = {}
    highest = 0
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            match = re.match(pattern, line)
            if match:
                identifier = match[1].upper()
                highest = max(highest, int(identifier[1:]))
                for key in re.findall(r"\[reconcile:([a-z0-9._-]+)\]", line):
                    if key in rows and rows[key] != identifier:
                        raise ValueError("conflicting reconciliation markers")
                    rows[key] = identifier
    return highest, rows


def preview(feature, gaps):
    if not isinstance(gaps, list):
        raise ValueError("expected a JSON list of gap keys")
    if (not feature.is_dir() or feature.absolute() != feature.resolve() or
            not feature.resolve().is_relative_to(Path.cwd())):
        raise ValueError("expected a local feature directory without links")
    amendment, amendments = history(feature / "architecture.md", r"^\s*\|?\s*[`*]*(A\d+)\b")
    task, tasks = history(feature / "tasks.md", r"^\s*[-*]\s+\[[ xX]\]\s+(T\d+)\b")
    result = []
    seen = set()
    for key in gaps:
        if not isinstance(key, str) or not re.fullmatch(r"[a-z]+\.[a-z0-9][a-z0-9._-]*", key):
            raise ValueError("expected kind.stable-slug")
        if key in seen:
            continue
        seen.add(key)
        kind = key.split(".", 1)[0]
        if kind == "amend":
            existing = amendments.get(key)
            if not existing:
                amendment += 1
            identifier = existing or f"A{amendment}"
        elif kind in WORK:
            existing = tasks.get(key)
            if not existing:
                task += 1
            identifier = existing or f"T{task:03d}"
        else:
            raise ValueError("unknown gap kind")
        result.append({"marker": f"[reconcile:{key}]", "id": identifier,
                       "type": WORK.get(kind, "Amendment"), "reuse": bool(existing)})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feature", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(preview(args.feature, json.load(sys.stdin)), indent=2))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

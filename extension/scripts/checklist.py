#!/usr/bin/env python3
"""Print architecture checklist items derived from an architecture record that passes the architecture check."""

import argparse
import re
import sys
from pathlib import Path

import check


def regroup(checklist):
    """Merge repeated category headings and renumber the items sequentially."""
    head, sections, current = [], {}, None
    for line in checklist.splitlines():
        if line.startswith("## "):
            current = sections.setdefault(line, [])
        elif current is None:
            head.append(line)
        elif line.startswith("- [ ] CHK"):
            current.append(line)
    lines, number = list(head), 0
    for heading, items in sections.items():
        lines += ["", heading, ""]
        for item in items:
            number += 1
            lines.append(re.sub(r"^- \[ \] CHK\d+", f"- [ ] CHK{number:03d}", item))
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="Project root")
    parser.add_argument("--impact", required=True, help="Project-relative feature impact JSON")
    parser.add_argument("--principles", help="Directory with the universal principle files")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"ERROR: project root is not a directory: {root}", file=sys.stderr)
        return 1
    try:
        principles = check.load_principles(root, args.principles)
        problems = check.check(root, args.impact, "architecture", principles)
        if problems.errors:
            for error in problems.errors:
                print(f"ERROR: {error}", file=sys.stderr)
            print("ERROR: no checklist was derived; the architecture record must pass the architecture check "
                  "first", file=sys.stderr)
            return 1
        print(regroup(check.checklist(root, args.impact, principles)))
    except (check.Invalid, OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

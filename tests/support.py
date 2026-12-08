"""Shared helpers for the architecture workflow tests.

A Project is a temporary copy of examples/cart laid out like an installed Spec Kit project (the universal
principles are installed where the preset puts them). Later stages are produced here the way an agent produces
them: by filling the shipped templates. The approval stamps these helpers write are synthetic test stamps, never
real reviews.
"""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CHECKER = REPO / "extension/scripts/check.py"
EXAMPLE = REPO / "examples/cart"
TEMPLATES = REPO / "extension/templates"
PLAN_TEMPLATE = REPO / "preset/templates/plan.md"
FEATURE = "specs/002-cart-discount"
IMPACT = f"{FEATURE}/impact.json"
PRINCIPLES = ".specify/presets/component-centric/principles"
STAMP = "approved by test-harness (synthetic stamp, not a real review) on 2026-12-08"

COMMENT = re.compile(r"<!--.*?-->", re.S)
MARKER = re.compile(r"TODO\(([^)]*)\)")
GATE_ROW = re.compile(r"^\| G10 \|.*$", re.M)
APPROVAL = re.compile(r"^- \*\*Approval\*\*:.*$", re.M)

PLAN_HEADER = """# Implementation Plan: Cart discount

**Branch**: `002-cart-discount` | **Spec**: [spec.md](spec.md)

## Summary

Shoppers can apply a percentage discount code to the cart total.

## Technical Context

**Language/Version**: Python 3.11

"""
PLAN_ROWS = "| TODO(component) | TODO(approach) | TODO(contract-compliance) |"
PLAN_VALUES = {
    "technology": "Python 3.11 standard library.",
    "data": "N/A — the code table is an in-memory constant owned by pricing.",
    "api": "In-process calls only; component contracts live in architecture/components.",
    "infrastructure": "N/A — plain modules in one deployable unit.",
    "configuration": "N/A — codes are constants in the example.",
    "observability": "N/A — callers observe errors through ValueError.",
    "security": "Codes are matched exactly; malformed input is rejected.",
    "migration": "cart.total is unchanged; the new entry is additive.",
    "consistency": "Every decision is attributed to a component; no contract is bypassed.",
}
PLAN_COMPONENTS = [
    {"component": "pricing", "approach": "Module-level table of codes.",
     "contract-compliance": "Implements pricing.discount exactly."},
    {"component": "cart", "approach": "Subtract the pricing discount from total().",
     "contract-compliance": "Consults pricing only through pricing.discount."},
]


def fill(text, values, rows=None):
    """Replace every TODO(name) marker the way an agent completes a template.

    values maps marker names to text. rows maps the stripped text of a placeholder table row either to a list
    of value dicts (one output row each) or to a string that replaces the whole table ("None — reason").
    """
    rows = rows or {}
    lines = []
    for line in COMMENT.sub("", text).splitlines():
        replacement = rows.get(line.strip())
        if isinstance(replacement, str):
            del lines[-2:]
            lines.append(replacement)
        elif replacement is not None:
            lines += [MARKER.sub(lambda match: row[match.group(1)], line) for row in replacement]
        else:
            lines.append(MARKER.sub(lambda match: values[match.group(1)], line))
    return "\n".join(lines) + "\n"


def principle_names():
    names = []
    for path in sorted((REPO / "principles").glob("*.md")):
        names += re.findall(r"^-\s+\*\*(.+?)\*\*\s*:", path.read_text(encoding="utf-8"), re.M)
    return names


class Project:
    def __init__(self, base, example=True):
        self.root = Path(base) / "project"
        if example:
            shutil.copytree(EXAMPLE, self.root, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            self.root.mkdir()
        shutil.copytree(REPO / "principles", self.root / PRINCIPLES)

    def read(self, path):
        return (self.root / path).read_text(encoding="utf-8")

    def write(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def edit(self, path, old, new):
        text = self.read(path)
        assert old in text, f"{old!r} is not in {path}"
        self.write(path, text.replace(old, new, 1))

    def remove(self, path):
        (self.root / path).unlink()

    def run(self, *args):
        return subprocess.run([sys.executable, str(CHECKER), "--root", str(self.root), *args],
                              text=True, capture_output=True)

    def check(self, phase="verify", impact=IMPACT):
        return self.run("--impact", impact, "--phase", phase)

    def approve(self, feature=FEATURE, stamp=STAMP):
        text = self.read(f"{feature}/architecture.md")
        assert APPROVAL.search(text)
        self.write(f"{feature}/architecture.md", APPROVAL.sub(f"- **Approval**: {stamp}", text))

    def record_technical_design(self, feature=FEATURE, rows=None, header=PLAN_HEADER):
        """Write plan.md as Stage B does: the plan template composed with the upstream plan, then filled in."""
        composed = PLAN_TEMPLATE.read_text(encoding="utf-8").replace("{CORE_TEMPLATE}", header)
        self.write(f"{feature}/plan.md", fill(composed, PLAN_VALUES, {PLAN_ROWS: rows or PLAN_COMPONENTS}))
        text = self.read(f"{feature}/architecture.md")
        self.write(f"{feature}/architecture.md", GATE_ROW.sub(
            "| G10 | Technical design is consistent with the architecture | pass | plan.md, Architecture "
            "consistency |", text))

    def complete(self):
        """Regenerate Stage B from the shipped plan template, proving the template yields a passing plan.

        The checked-in example already has an equivalent plan.md; tests that mutate the project start here so
        that they exercise the template as well.
        """
        self.record_technical_design()


class WorkflowCase(unittest.TestCase):
    example = True

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        self.project = Project(temp.name, example=self.example)

    def assertPasses(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def assertFails(self, result, *needles):
        self.assertNotEqual(result.returncode, 0, result.stdout)
        for needle in needles:
            self.assertIn(needle, result.stderr)

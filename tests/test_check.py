import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CHECKER = REPO / "extension/scripts/check.py"
EXAMPLE = REPO / "examples/cart"


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "project"
        shutil.copytree(EXAMPLE, self.root, ignore=shutil.ignore_patterns("__pycache__"))
        self.registry_path = self.root / "architecture/registry.json"
        self.impact_path = self.root / "specs/001-cart-total/impact.json"
        self.registry = json.loads(self.registry_path.read_text())
        self.impact = json.loads(self.impact_path.read_text())

    def run_check(self, valid, diagnostic):
        self.registry_path.write_text(json.dumps(self.registry))
        self.impact_path.write_text(json.dumps(self.impact))
        result = subprocess.run(
            [sys.executable, str(CHECKER), "--root", str(self.root),
             "--impact", "specs/001-cart-total/impact.json"],
            text=True, capture_output=True,
        )
        self.assertEqual(result.returncode == 0, valid, result.stderr)
        self.assertIn(diagnostic, result.stdout + result.stderr)

    def test_valid_reports_unverified_scope(self):
        self.run_check(True, "UNVERIFIED")

    def test_unknowns_block(self):
        self.impact["unknowns"] = ["Ownership unresolved"]
        self.run_check(False, "unresolved unknowns")

    def test_missing_and_unknown_impact_are_rejected(self):
        self.impact["components"][0]["id"] = "missing"
        self.run_check(False, "unknown component")
        self.impact["components"] = []
        self.run_check(False, "non-empty")

    def test_missing_evidence_and_contract_are_rejected(self):
        self.impact["components"][0]["evidence"] = ["missing"]
        self.run_check(False, "not a file")
        self.impact["components"][0]["evidence"] = ["tests/test_cart.py"]
        self.registry["components"][0]["contract"] = "missing"
        self.run_check(False, "not a file")

    def test_disallowed_and_cyclic_dependencies(self):
        other = dict(self.registry["components"][0], id="other", dependencies=[])
        self.registry["components"].append(other)
        self.registry["dependency_policy"]["allowed"]["other"] = ["cart"]
        self.registry["components"][0]["dependencies"] = ["other"]
        self.run_check(False, "not allowed")
        self.registry["dependency_policy"]["allowed"]["cart"] = ["other"]
        other["dependencies"] = ["cart"]
        self.run_check(False, "cycle")

    def test_paths_cannot_escape(self):
        self.impact["components"][0]["evidence"] = ["../outside"]
        self.run_check(False, "project-relative")
        (self.root / "escape").symlink_to(self.root.parent, target_is_directory=True)
        self.registry["components"][0]["path"] = "escape"
        self.impact["components"][0]["evidence"] = ["tests/test_cart.py"]
        self.run_check(False, "escapes project root")

    def test_malformed_json_is_an_error(self):
        self.registry_path.write_text('{"version":1,"version":1}')
        result = subprocess.run(
            [sys.executable, str(CHECKER), "--root", str(self.root),
             "--impact", "specs/001-cart-total/impact.json"],
            text=True, capture_output=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("duplicate JSON key", result.stderr)

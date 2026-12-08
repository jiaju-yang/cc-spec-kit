import json
import unittest

from support import IMPACT, WorkflowCase


class CheckTests(WorkflowCase):
    """Registry, impact and path diagnostics; the complete example feature is the passing baseline."""

    def setUp(self):
        super().setUp()
        self.registry_path = self.project.root / "architecture/registry.json"
        self.impact_path = self.project.root / IMPACT
        self.registry = json.loads(self.registry_path.read_text())
        self.impact = json.loads(self.impact_path.read_text())

    def run_check(self, valid, diagnostic):
        self.registry_path.write_text(json.dumps(self.registry))
        self.impact_path.write_text(json.dumps(self.impact))
        result = self.project.check()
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
        (self.project.root / "escape").symlink_to(self.project.root.parent, target_is_directory=True)
        self.registry["components"][0]["path"] = "escape"
        self.impact["components"][0]["evidence"] = ["tests/test_cart.py"]
        self.run_check(False, "escapes project root")

    def test_malformed_json_is_an_error(self):
        self.registry_path.write_text('{"version":1,"version":1}')
        result = self.project.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("duplicate JSON key", result.stderr)

    def test_planned_components_may_lack_their_directory_until_verify(self):
        self.registry["components"][1]["status"] = "planned"
        self.registry["components"][1]["path"] = "src/not-yet"
        self.registry_path.write_text(json.dumps(self.registry))
        self.assertPasses(self.project.check("tasks"))
        self.assertFails(self.project.check("verify"), "still planned")

    def test_forbidden_dependencies_cannot_be_declared_or_allowed(self):
        self.registry["components"][1]["dependencies"] = ["cart"]
        self.run_check(False, "is not allowed")
        self.registry["dependency_policy"]["allowed"]["pricing"] = ["cart"]
        self.run_check(False, "dependency pricing -> cart is forbidden")
        self.registry["components"][1]["dependencies"] = []
        self.run_check(False, "both allowed and forbidden")

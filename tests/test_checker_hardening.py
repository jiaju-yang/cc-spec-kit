"""Regression tests for ways an incomplete or misclassified architecture could otherwise slip through."""

import json
import re
import unittest

from support import FEATURE, IMPACT, REPO, WorkflowCase

SPEC = f"{FEATURE}/spec.md"
RECORD = f"{FEATURE}/architecture.md"
TASKS = f"{FEATURE}/tasks.md"
PRICING_CONTRACT = "architecture/components/pricing/contract.md"


class FingerprintTests(WorkflowCase):
    def test_hard_wrapped_requirements_are_fingerprinted_in_full(self):
        """Wrapping changes nothing; changing a wrapped continuation line is a requirement change."""
        wrapped = "minus the discount,\n  in integer cents."
        self.project.edit(SPEC, "minus the discount, in integer cents.", wrapped)
        self.assertPasses(self.project.check("architecture"))
        self.project.edit(SPEC, wrapped, "minus the discount,\n  in whole dollars.")
        self.assertFails(self.project.check("architecture"),
                         "requirements changed since the architecture was allocated: FR-002")

    def test_wrapped_acceptance_scenarios_are_fingerprinted_in_full(self):
        wrapped = "is requested,\n   **Then** it is 900."
        self.project.edit(SPEC, "is requested, **Then** it is 900.", wrapped)
        self.assertPasses(self.project.check("architecture"))
        self.project.edit(SPEC, wrapped, "is requested,\n   **Then** it is 950.")
        self.assertFails(self.project.check("architecture"), "US1-AS1")


class NewComponentTests(WorkflowCase):
    def test_every_edge_into_a_new_component_must_be_listed(self):
        self.project.edit(RECORD, "| cart | pricing | add | pricing.discount |\n", "")
        self.assertFails(self.project.check("architecture"),
                         "cart depends on new component pricing; list cart -> pricing")

    def test_every_contract_entry_of_a_new_component_must_be_listed(self):
        entry = "\n## refund: Refund a discount\n\n" + "".join(
            f"- **{label}**: Stated.\n" for label in (
                "Inputs", "Outputs", "Preconditions", "Postconditions", "Errors and failure behavior",
                "Data ownership", "Interaction", "Consistency and atomicity", "Concurrency"))
        self.project.write(PRICING_CONTRACT, self.project.read(PRICING_CONTRACT) + entry)
        self.assertFails(self.project.check("architecture"),
                         "new component pricing defines contract pricing.refund")

    def test_a_planned_component_cannot_be_declared_internal(self):
        registry = json.loads(self.project.read("architecture/registry.json"))
        registry["components"][1]["status"] = "planned"
        self.project.write("architecture/registry.json", json.dumps(registry))
        self.project.edit(RECORD, "| pricing | new |", "| pricing | internal |")
        self.assertFails(self.project.check("architecture"), "planned in the registry and has no implementation")


class SubstanceTests(WorkflowCase):
    def test_bare_none_or_n_a_is_not_evidence_a_plan_or_a_test(self):
        for pattern, replacement, message in (
                (r"\| Contract tests for each code, rounding down and rejected codes \|", "| none |",
                 "FR-001 has no planned tests"),
                (r"^(\| G1 \|[^|]*\| pass \|).*$", r"\1 n/a |", "G1 has no evidence"),
                (r"^\| cart \| Component and contract tests.*$", "| cart | n/a |",
                 "no component/contract test plan for cart"),
                (r"^\| cart -> pricing \| tests/test_cart_pricing.py.*$", "| cart -> pricing | none |",
                 "no integration test plan for the new dependency cart -> pricing")):
            with self.subTest(message=message):
                project = type(self.project)(self.temp / re.sub(r"\W+", "-", message))
                text = project.read(RECORD)
                changed = re.sub(pattern, replacement, text, count=1, flags=re.M)
                self.assertNotEqual(changed, text)
                project.write(RECORD, changed)
                self.assertFails(project.check("architecture"), message)

    def test_n_a_with_a_reason_is_accepted(self):
        self.project.edit(RECORD, "| G9 | Data integrity, atomicity, concurrency and failure isolation have been "
                                  "considered where relevant | pass |",
                          "| G9 | Data integrity, atomicity, concurrency and failure isolation have been "
                          "considered where relevant | n/a |")
        self.project.edit(RECORD, "Both contracts state atomicity and concurrency;",
                          "n/a: no state crosses a boundary; both contracts state atomicity and concurrency;")
        self.assertPasses(self.project.check("architecture"))


class ParserTests(WorkflowCase):
    def test_comments_and_code_fences_in_tasks_are_not_tasks(self):
        template = (REPO / "preset/templates/tasks.md").read_text(encoding="utf-8")
        example = re.search(r"<!--.*?-->", template, re.S).group(0)
        fenced = "\n```text\n- [ ] T099 [US1] Implement x in src/cart/x.py\n  - Trace: component=cart; contract=x.y\n```\n"
        self.project.write(TASKS, self.project.read(TASKS) + "\n" + example + fenced)
        self.assertPasses(self.project.check("tasks"))

    def test_unusual_characters_give_clean_errors_not_tracebacks(self):
        self.project.edit(RECORD, "| SC-001 | 5624585b |", "| SC-001¹ | 5624585b |")
        result = self.project.check("tasks")
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("Traceback", result.stderr)
        registry = json.loads(self.project.read("architecture/registry.json"))
        registry["components"][0]["path"] = "src/\u0000"
        self.project.write("architecture/registry.json", json.dumps(registry))
        result = self.project.check("tasks")
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("Traceback", result.stderr)
        self.assertIn("ERROR:", result.stderr)


if __name__ == "__main__":
    unittest.main()

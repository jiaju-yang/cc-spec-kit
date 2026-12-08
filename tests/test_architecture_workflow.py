"""Workflow scenarios: component design is mandatory in the plan and is enforced by the checker."""

import json
import re
import shutil
import unittest

from support import FEATURE, IMPACT, TEMPLATES, WorkflowCase, fill, principle_names

LEDGER = "specs/001-ledger"
LEDGER_IMPACT = f"{LEDGER}/impact.json"
LEDGER_SPEC = """# Feature Specification: Ledger

**Feature Branch**: `001-ledger`

## User Scenarios & Testing

### User Story 1 - Keep an account balance (Priority: P1)

As a bookkeeper, I can record deposits and withdrawals and read the balance.

**Acceptance Scenarios**:

1. **Given** an account with a balance of 100, **When** 50 is deposited, **Then** the balance is 150.
2. **Given** an account with a balance of 100, **When** 150 is withdrawn, **Then** the withdrawal is rejected.

## Requirements

### Functional Requirements

- **FR-001**: The system MUST apply deposits to an account balance.
- **FR-002**: The system MUST reject a withdrawal that exceeds the balance.
"""
LEDGER_TASKS = """# Tasks: Ledger

## Phase 3: User Story 1 - Keep an account balance (Priority: P1)

- [ ] T001 [P] [US1] Component test for the ledger in tests/test_ledger.py
  - Trace: component=ledger; contract=ledger.apply; covers=FR-001, FR-002, US1-AS1, US1-AS2; test=component
- [ ] T002 [P] [US1] Contract test for ledger.apply in tests/test_ledger.py
  - Trace: component=ledger; contract=ledger.apply; covers=FR-001, FR-002; test=contract
- [ ] T003 [US1] Implement ledger.apply in src/ledger/__init__.py
  - Trace: component=ledger; contract=ledger.apply; covers=FR-001, FR-002, US1-AS1, US1-AS2
"""
ROW = {
    "allocation": "| TODO(item) | TODO(rev) | TODO(components) | TODO(contracts) | TODO(planned-tests) | |",
    "decomposition": "| TODO(component) | TODO(change) | TODO(rationale) |",
    "contracts": "| TODO(contract) | TODO(change) | TODO(compatibility) |",
    "dependencies": "| TODO(from) | TODO(to) | TODO(change) | TODO(contracts) |",
    "invariants": "| TODO(invariant) | TODO(relation) | |",
    "component-tests": "| TODO(component) | TODO(plan) |",
    "integration-tests": "| TODO(from) -> TODO(to) | TODO(plan) |",
    "principles": "| TODO(principle) | TODO(result) | TODO(evidence) |",
}


def template(name):
    return (TEMPLATES / name).read_text(encoding="utf-8")


def ledger_documents(project, revisions):
    """What an agent produces in Stage A for a new project: canonical artifacts plus the feature record."""
    project.write("architecture/registry.json", json.dumps({
        "version": 1, "invariants": "architecture/invariants.md",
        "components": [{"id": "ledger", "path": "src/ledger", "status": "planned",
                        "spec": "architecture/components/ledger/spec.md",
                        "contract": "architecture/components/ledger/contract.md", "dependencies": []}],
        "dependency_policy": {"allowed": {"ledger": []}}}))
    project.write("architecture/invariants.md", fill(template("invariants.md"), {
        "statement": "An account balance is never negative.",
        "source": "contract ledger.apply and the correctness and reliability principle",
        "verification": "contract tests of ledger.apply"}))
    project.write("architecture/components/ledger/spec.md", fill(template("component-spec.md"), {
        "name": "Ledger", "id": "ledger", "purpose": "Own account balances and the rules for changing them.",
        "responsibility": "Apply deposits and withdrawals to account balances.",
        "owned": "Balances and the rule that a balance never goes negative.",
        "not-owned": "Reporting and persistence; no component owns them yet.",
        "concept": "Account, balance and signed amount.",
        "requirements": "`001-ledger`: FR-001, FR-002.",
        "component-dependencies": "None.", "external-dependencies": "None.",
        "component-tests": "Apply amounts to an in-memory ledger and assert on balances.",
        "contract-tests": "One test per outcome of ledger.apply, including the rejected withdrawal.",
        "test-boundaries": "Inside: balances and rules. Outside: where balances are stored.",
        "test-doubles": "None.", "integration-tests": "None yet; there are no dependencies."}))
    project.write("architecture/components/ledger/contract.md", fill(template("component-contract.md"), {
        "name": "Ledger", "id": "ledger", "entry-id": "apply", "title": "Apply a signed amount to a balance",
        "inputs": "An account and a signed integer amount.",
        "outputs": "The new balance.",
        "preconditions": "The account exists.",
        "postconditions": "The new balance equals the old balance plus the amount and is never negative.",
        "errors": "An amount that would make the balance negative is rejected and nothing changes.",
        "data-ownership": "The ledger owns balances.",
        "interaction": "Synchronous call.",
        "consistency": "One atomic update per call.",
        "concurrency": "Calls on one account are serialized."}))
    project.write(f"{LEDGER}/spec.md", LEDGER_SPEC)
    project.write(LEDGER_IMPACT, json.dumps({
        "version": 1, "feature": "001-ledger", "summary": "Keep account balances.",
        "components": [{"id": "ledger", "change": "Introduce the ledger.", "evidence": []}], "unknowns": []}))
    allocation = [{"item": item, "rev": revisions[item], "components": "ledger", "contracts": "ledger.apply",
                   "planned-tests": "component and contract tests"}
                  for item in ("FR-001", "FR-002", "US1-AS1", "US1-AS2")]
    gate = {f"g{n}-{kind}": ("pass" if kind == "result" else "evidence in the sections above")
            for n in range(1, 10) for kind in ("result", "evidence")}
    gate.update({"g5-result": "n/a", "g5-evidence": "n/a: one component, so no dependency directions.",
                 "g6-result": "n/a", "g6-evidence": "n/a: one component, so no cycles."})
    values = dict(gate, **{
        "feature title": "Ledger", "feature-id": "001-ledger",
        "responsibilities": "Applying deposits and withdrawals, and the non-negative balance rule.",
        "candidates": "A single ledger component; a separate overdraft component was rejected as fragmentation.",
        "boundary-justification": "One cohesive responsibility with one owner of balance data; splitting adds nothing.",
        "interactions": "No interactions: the ledger depends on nothing.",
        "cycles": "None possible with a single component.",
        "graph": 'ledger["ledger (planned)"]',
        "gate-result": "passed", "open-issues": "none", "approval": "pending"})
    project.write(f"{LEDGER}/architecture.md", fill(template("architecture.md"), values, {
        ROW["allocation"]: allocation,
        ROW["decomposition"]: [{"component": "ledger", "change": "new", "rationale": "Owns balances."}],
        ROW["contracts"]: [{"contract": "ledger.apply", "change": "new", "compatibility": "New contract."}],
        ROW["dependencies"]: "None — the ledger depends on no component.",
        ROW["invariants"]: [{"invariant": "INV-001", "relation": "introduced"}],
        ROW["component-tests"]: [{"component": "ledger", "plan": "Component and contract tests."}],
        ROW["integration-tests"]: "None — there are no dependencies.",
        ROW["principles"]: [{"principle": name, "result": "pass", "evidence": "Single cohesive component."}
                            for name in principle_names()]}))


def revisions_of(project, impact):
    result = project.run("--impact", impact, "--requirements")
    assert result.returncode == 0, result.stderr
    return {line.split("\t")[0]: line.split("\t")[1] for line in result.stdout.splitlines()}


def spec_revisions(project):
    """Stage A starts with a stub impact file; the checker then supplies each requirement's revision."""
    project.write(LEDGER_IMPACT, json.dumps({"version": 1, "feature": "001-ledger", "summary": "Ledger.",
                                              "components": [], "unknowns": []}))
    return revisions_of(project, LEDGER_IMPACT)


class NewProjectTests(WorkflowCase):
    example = False

    def test_new_project_cannot_plan_without_component_design_and_progresses_through_every_phase(self):
        """A new project: no design, then Stage A from the templates, the gate, Stage B, tasks, implementation."""
        project = self.project
        project.write(f"{LEDGER}/spec.md", LEDGER_SPEC)
        self.assertFails(project.check("architecture", LEDGER_IMPACT), "registry")

        ledger_documents(project, spec_revisions(project))
        result = project.check("architecture", LEDGER_IMPACT)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("approval of the architecture is pending", result.stdout)

        self.assertFails(project.check("plan", LEDGER_IMPACT), "approval is still pending",
                         f"{LEDGER}/plan.md: missing")
        project.approve(LEDGER)
        project.record_technical_design(LEDGER, rows=[{
            "component": "ledger", "approach": "A dictionary of balances.",
            "contract-compliance": "Implements ledger.apply and rejects overdrafts."}])
        self.assertPasses(project.check("plan", LEDGER_IMPACT))

        self.assertFails(project.check("tasks", LEDGER_IMPACT), f"{LEDGER}/tasks.md: missing")
        project.write(f"{LEDGER}/tasks.md", LEDGER_TASKS)
        self.assertPasses(project.check("tasks", LEDGER_IMPACT))

        self.assertFails(project.check("verify", LEDGER_IMPACT), "evidence must be a non-empty array")
        project.write("src/ledger/__init__.py", "def apply(balance, amount):\n    return balance + amount\n")
        project.write("tests/test_ledger.py", "# component and contract tests\n")
        impact = json.loads(project.read(LEDGER_IMPACT))
        impact["components"][0]["evidence"] = ["src/ledger/__init__.py", "tests/test_ledger.py"]
        project.write(LEDGER_IMPACT, json.dumps(impact))
        self.assertFails(project.check("verify", LEDGER_IMPACT), "still planned")
        project.edit("architecture/registry.json", '"planned"', '"active"')
        self.assertPasses(project.check("verify", LEDGER_IMPACT))


class StageOrderTests(WorkflowCase):
    def test_checked_in_example_passes_every_phase(self):
        for phase in ("architecture", "plan", "tasks", "verify"):
            with self.subTest(phase=phase):
                self.assertPasses(self.project.check(phase))

    def test_technical_design_is_refused_until_it_is_recorded_and_the_gate_closed(self):
        """Without Stage B (plan.md) and with G10 pending, every phase after architecture is refused."""
        self.project.remove(f"{FEATURE}/plan.md")
        self.project.edit(f"{FEATURE}/architecture.md", "| G10 | Technical design is consistent with the architecture | pass |",
                          "| G10 | Technical design is consistent with the architecture | pending |")
        self.assertPasses(self.project.check("architecture"))
        self.assertFails(self.project.check("plan"), "G10", "plan.md: missing")
        self.project.complete()
        self.assertPasses(self.project.check("verify"))

    def test_technical_planning_cannot_skip_architecture_design(self):
        self.project.complete()
        self.project.remove(f"{FEATURE}/architecture.md")
        for phase in ("architecture", "plan", "tasks", "verify"):
            with self.subTest(phase=phase):
                self.assertFails(self.project.check(phase), "architecture.md: missing")

    def test_architecture_sections_cannot_be_omitted(self):
        self.project.complete()
        text = self.project.read(f"{FEATURE}/architecture.md")
        self.project.write(f"{FEATURE}/architecture.md", text.replace("## Contract changes", "## Notes"))
        self.assertFails(self.project.check("plan"), "missing section '## Contract changes'")

    def test_stage_b_filled_in_before_approval_is_rejected(self):
        self.project.complete()
        text = self.project.read(f"{FEATURE}/architecture.md")
        text = re.sub(r"^- \*\*Approval\*\*:.*$", "- **Approval**: pending", text, flags=re.M)
        self.project.write(f"{FEATURE}/architecture.md", text[:text.index("## Amendments")] +
                           "## Amendments\n\nNone — not yet approved.\n")
        self.assertFails(self.project.check("architecture"), "Stage B must start only after")

    def test_failed_gate_rows_and_open_issues_block_progress(self):
        self.project.complete()
        path = f"{FEATURE}/architecture.md"
        self.project.edit(path, "| G4 | Component contracts are sufficiently specified | pass |",
                          "| G4 | Component contracts are sufficiently specified | fail |")
        self.assertFails(self.project.check("architecture"), "recorded as passed but G4 failed")
        self.project.edit(path, "- **Gate result**: passed", "- **Gate result**: failed")
        self.assertFails(self.project.check("architecture"), "has not passed")
        self.project.edit(path, "| G4 | Component contracts are sufficiently specified | fail |",
                          "| G4 | Component contracts are sufficiently specified | pass |")
        self.project.edit(path, "- **Gate result**: failed", "- **Gate result**: passed")
        self.project.edit(path, "- **Open issues**: none", "- **Open issues**: contract rounding unclear")
        self.assertFails(self.project.check("architecture"), "'Open issues' is not 'none'")

    def test_incomplete_architecture_is_never_accepted_as_approved(self):
        self.project.complete()
        self.project.edit("architecture/components/pricing/contract.md", "Stateless and read-only",
                          "TODO and read-only")
        self.assertFails(self.project.check("plan"), "unresolved marker 'TODO'")

    def test_approval_cannot_be_waived_when_components_contracts_or_dependencies_change(self):
        self.project.complete()
        self.project.approve(stamp="not required (the change is small)")
        self.assertFails(self.project.check("plan"), "human approval is required",
                         "cart is contract-change", "pricing is new", "dependency cart -> pricing added")

    def test_pending_approval_blocks_every_phase_after_architecture(self):
        self.project.complete()
        self.project.approve(stamp="pending")
        for phase in ("plan", "tasks", "verify"):
            with self.subTest(phase=phase):
                self.assertFails(self.project.check(phase), "approval is still pending")

    def test_principle_review_must_cover_every_universal_principle(self):
        self.project.complete()
        path = f"{FEATURE}/architecture.md"
        text = self.project.read(path)
        self.project.write(path, re.sub(r"^\| Explicit failure semantics \|.*\n", "", text, flags=re.M))
        self.assertFails(self.project.check("architecture"), "principle review lacks: Explicit failure semantics")


class RequirementChangeTests(WorkflowCase):
    def setUp(self):
        super().setUp()
        self.project.complete()
        self.spec = f"{FEATURE}/spec.md"
        self.record = f"{FEATURE}/architecture.md"

    def test_changed_requirement_triggers_scoped_impact_analysis(self):
        """FR-002 changes: only its row is flagged, with the components, contracts and tasks it touches."""
        self.project.edit(self.spec, "minus the discount, in integer cents",
                          "minus the discount, in integer cents, never below zero")
        result = self.project.check("architecture")
        self.assertFails(result, "requirements changed since the architecture was allocated: FR-002",
                         "Affected components: cart, pricing",
                         "contracts: cart.total-with-discount, pricing.discount", "tasks: T004, T005, T008")
        self.assertNotIn("FR-001 (", result.stderr)
        self.assertNotIn("FR-003 (", result.stderr)

    def test_new_requirement_must_be_allocated(self):
        self.project.edit(self.spec, "### Functional Requirements\n",
                          "### Functional Requirements\n\n- **FR-004**: The system MUST log every rejected code.\n")
        self.assertFails(self.project.check("architecture"), "not allocated to a component: FR-004")

    def test_removed_requirement_leaves_a_stale_row(self):
        text = self.project.read(self.spec)
        self.project.write(self.spec, re.sub(r"^- \*\*FR-003\*\*.*\n", "", text, flags=re.M))
        self.assertFails(self.project.check("architecture"), "FR-003 is not in spec.md")

    def test_amendment_records_the_analysis_and_restores_the_check(self):
        self.project.edit(self.spec, "minus the discount, in integer cents",
                          "minus the discount, in integer cents, never below zero")
        revisions = revisions_of(self.project, IMPACT)
        text = self.project.read(self.record)
        text = re.sub(r"^(\| FR-002 \| )[0-9a-f]{8}", rf"\g<1>{revisions['FR-002']}", text, flags=re.M)
        row = ("| A2 | 2026-12-08 | FR-002 tightened: totals never go below zero | cart.total-with-discount "
               "already guarantees this; only its postcondition wording and one test change | cart | "
               "cart.total-with-discount | T004, T005 | not required (no boundary, contract or dependency "
               "change) |\n")
        self.project.write(self.record, text.rstrip("\n") + "\n" + row)
        self.assertPasses(self.project.check("verify"))

    def test_amendment_awaiting_approval_blocks_later_phases(self):
        text = self.project.read(self.record).rstrip("\n")
        row = ("\n| A2 | 2026-12-08 | A new dependency is proposed | impact analysis recorded | cart | "
               "cart.total | T008 | pending |\n")
        self.project.write(self.record, text + row)
        self.assertPasses(self.project.check("architecture"))
        self.assertFails(self.project.check("plan"), "A2 is still pending approval")

    def test_requirement_revisions_are_reported_for_the_allocation_table(self):
        revisions = revisions_of(self.project, IMPACT)
        self.assertEqual(sorted(revisions), ["FR-001", "FR-002", "FR-003", "SC-001", "US1-AS1", "US1-AS2",
                                             "US1-AS3"])
        for item, revision in revisions.items():
            self.assertIn(f"| {item} | {revision} |", self.project.read(self.record))


class CommandLineTests(WorkflowCase):
    def test_verify_is_the_default_phase(self):
        self.project.complete()
        self.assertEqual(self.project.run("--impact", IMPACT).stdout, self.project.check("verify").stdout)

    def test_impact_is_required_unless_printing_the_graph(self):
        self.assertFails(self.project.run(), "--impact is required")

    def test_dependency_graph_shows_direction_and_forbidden_edges(self):
        result = self.project.run("--graph")
        self.assertPasses(result)
        self.assertIn("cart --> pricing", result.stdout)
        self.assertIn("%% forbidden: pricing -> cart", result.stdout)

    def test_missing_principles_are_reported_not_silently_skipped(self):
        shutil.rmtree(self.project.root / ".specify")
        result = self.project.check("architecture")
        self.assertPasses(result)
        self.assertIn("principle coverage was not verified", result.stdout)

    def test_legacy_feature_without_architecture_design_is_rejected(self):
        """A 0.2-style feature (free-form spec, no architecture record) cannot pass the mandatory design."""
        result = self.project.check("verify", "specs/001-cart-total/impact.json")
        self.assertFails(result, "specs/001-cart-total/architecture.md: missing")


if __name__ == "__main__":
    unittest.main()

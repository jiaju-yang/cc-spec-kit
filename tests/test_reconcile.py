"""Executable scope and planning tests. Semantic decisions are fixture inputs, not AI results."""

import json
import subprocess
import sys

from support import FEATURE, REPO, WorkflowCase


HELPERS = REPO / "preset/scripts"


class ReconcileCase(WorkflowCase):
    def run_helper(self, script, *args, stdin=None):
        return subprocess.run([sys.executable, "-B", HELPERS / script, *args],
                              cwd=self.project.root, text=True, capture_output=True, input=stdin)

    def preview(self, *keys):
        result = self.run_helper("reconcile_plan.py", FEATURE, stdin=json.dumps(keys))
        self.assertPasses(result)
        return json.loads(result.stdout)


class ScopeTests(ReconcileCase):
    def git(self, *args):
        return subprocess.check_output(["git", "-c", "user.name=Fixture", "-c",
                                        "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
                                        "-c", "core.hooksPath=/dev/null", *args],
                                       cwd=self.project.root, text=True).strip()

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def setUp(self):
        super().setUp()
        self.git("init", "-q")
        self.project.write("ui.js", "discovery.disabled = true;\n")
        self.project.write("old", "original\n")
        self.project.write("origin.js", "const origin = request.headers.origin;\n")
        self.start = self.commit("initial")
        self.git("branch", "baseline", self.start)

    def inventory(self, *args):
        result = self.run_helper("reconcile.py", *args)
        self.assertPasses(result)
        return json.loads(result.stdout)

    def snapshot(self):
        root = self.project.root
        return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}

    def test_root_single_nonconsecutive_range_base_and_revert(self):
        self.git("mv", "old", "new name")
        first = self.commit("move")
        self.project.write("other", "not selected")
        middle = self.commit("unrelated")
        self.project.write("ui.js", "discovery.disabled = false;\n")
        last = self.commit("enable")
        self.assertEqual(self.inventory(first[:8])["commits"][0]["files"], [
            {"status": "R100", "from": "old", "path": "new name", "at_head": "same"}])
        self.assertFalse(self.inventory(self.start)["commits"][0]["parents"])
        for args, expected in [
                ((first, last, first), [first, last]),
                ((self.start + ".." + last,), [first, middle, last]),
                (("--base", "baseline"), [first, middle, last]),
                ((last + ".." + last,), [])]:
            with self.subTest(args=args):
                self.assertEqual([c["sha"] for c in self.inventory(*args)["commits"]], expected)
        self.project.write("ui.js", "discovery.disabled = true;\n")
        self.commit("revert enable")
        self.assertEqual(self.inventory(last)["commits"][0]["files"][0]["at_head"], "preimage")
        self.assertNotIn("ui.js", {row["path"] for row in self.inventory("--base", "baseline")["net"]})
        self.project.write("ui.js", "discovery.disabled = !available;\n")
        self.commit("different behavior")
        self.assertEqual(self.inventory(last)["commits"][0]["files"][0]["at_head"], "different")

    def test_layers_dry_run_and_unrelated_work_are_untouched(self):
        self.project.write("ui.js", "staged")
        self.git("add", "ui.js")
        self.project.write("ui.js", "unstaged")
        self.project.remove("old")
        self.project.write("a\nb", "untracked")
        self.project.write(".env", "DO_NOT_PRINT_FIXTURE")
        self.project.write(".git/info/exclude", "ignored\n")
        self.project.write("ignored", "ignored")
        before = self.snapshot()
        data = self.inventory("--dry-run", "--working-tree")
        self.assertTrue(data["dry_run"])
        self.assertNotIn("DO_NOT_PRINT_FIXTURE", json.dumps(data))
        work = data["changes"]
        self.assertEqual(work, self.inventory()["changes"])
        self.assertEqual(work["staged"], [{"path": "ui.js", "status": "M"}])
        self.assertEqual(work["unstaged"], [{"path": "old", "status": "D"},
                                            {"path": "ui.js", "status": "M"}])
        self.assertEqual({row["path"] for row in work["untracked"]}, {".env", "a\nb"})
        scoped = self.inventory("--dry-run", self.start)
        self.assertEqual(scoped["excluded_workspace"], work)
        self.assertNotIn(".env", str(scoped["commits"]))
        self.assertEqual(before, self.snapshot())

    def test_errors_never_fall_back(self):
        for args in ((), ("--working-tree",), ("--dry-run",)):
            self.assertFails(self.run_helper("reconcile.py", *args), "clean working tree")
        self.project.write("unrelated", "do not include")
        for args in [("deadbeef",), ("HEAD", "invalid"), ("--base", "missing"),
                     ("--base", "baseline", "HEAD"), ("--working-tree", "HEAD"),
                     ("--working-tree", "--base", "baseline"), ("HEAD..",), ("..HEAD",),
                     ("HEAD...HEAD",), ("HEAD..bad",), ("HEAD..HEAD", "HEAD"),
                     ("--dry",), ("--dry-run", "--dry-run"), ("--base=baseline", "--base=baseline"),
                     ("--unknown",), ("--",), ("HEAD;echo",)]:
            with self.subTest(args=args):
                result = self.run_helper("reconcile.py", *args)
                self.assertFails(result, "error:")
                self.assertEqual(result.stdout, "")

    def test_local_deployment_and_dashboard_fixture(self):
        self.project.write("compose.yaml", "services:\n  app:\n    build: .\n")
        self.project.write("bootstrap.sh", "init_tls\ninit_credentials\nprompt_admin\n")
        a = self.commit("local compose and interactive bootstrap")
        self.project.write("ui.js", 'discovery.disabled = true;\n'
                           'discovery.title = reason;\n'
                           'discovery.setAttribute("aria-describedby", "missing-id");\n')
        self.project.write("origin.js", "const origin = new URL(request.url).origin;\n")
        b = self.commit("disabled reason and Firefox Origin compatibility")
        before = self.snapshot()
        records = self.inventory("--dry-run", a, b)["commits"]
        self.assertEqual([[f["path"] for f in r["files"]] for r in records],
                         [["bootstrap.sh", "compose.yaml"], ["origin.js", "ui.js"]])
        # Supply the reviewed outcomes from the manual scenario. No classifier is simulated.
        plan = self.preview("deployment.compose", "tests.firefox", "defect.discovery-description")
        self.assertEqual([item["type"] for item in plan],
                         ["Deployment verification", "Missing automated tests", "Implementation correction"])
        self.assertEqual(before, self.snapshot())

    def test_cart_behavior_changes_are_not_proved_by_metadata(self):
        source = "src/pricing/__init__.py"
        spec = self.project.read(f"{FEATURE}/spec.md")
        original = self.project.read(source)
        # Each case has an independently known behavioral oracle, not a text classifier.
        cases = [
            ("internal refactor", original.replace("_PERCENT", "_RATES"), True),
            ("incompatible error contract", original.replace('raise ValueError("unknown discount code")',
                                                            "return 0"), False),
            ("restore FR-003", original, True),
            ("violate INV-002", original.replace('"HALF": 50', '"HALF": 150'), False),
            ("new unapproved automatic promotion", original.replace(
                "    return subtotal_cents *", "    if subtotal_cents >= 10000:\n"
                "        return subtotal_cents\n    return subtotal_cents *"), True),
        ]
        for message, content, passes in cases:
            with self.subTest(change=message):
                self.project.write(source, content)
                sha = self.commit(message)
                before = self.snapshot()
                files = self.inventory("--dry-run", sha)["commits"][0]["files"]
                self.assertEqual(files, [{"status": "M", "path": source, "at_head": "same"}])
                self.assertEqual(before, self.snapshot())
                self.assertPasses(self.project.check("verify"))
                regression = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover",
                                             "-s", "tests", "-p", "test_pricing.py"],
                                            cwd=self.project.root, capture_output=True, text=True)
                self.assertIn("Ran 5 tests", regression.stderr)
                if passes:
                    self.assertPasses(regression)
                else:
                    self.assertFails(regression, "AssertionError")
                self.assertEqual(self.project.read(f"{FEATURE}/spec.md"), spec)


class PlanningTests(ReconcileCase):
    def test_pending_amendment_and_repeated_preview_preserve_history(self):
        architecture = f"{FEATURE}/architecture.md"
        tasks = f"{FEATURE}/tasks.md"
        impact = self.project.read(f"{FEATURE}/impact.json")
        original = self.project.read(tasks)
        pending = (self.project.read(architecture).rstrip() +
                   "\n| A7 | 2026-12-08 | Separate request | Pending review of cart | cart | "
                   "cart.total | T008 | pending |\n")
        self.project.write(architecture, pending)
        self.assertFails(self.project.check("plan"), "A7 is still pending approval")
        keys = ["amend.cart-rounding", "tests.cart-rounding", "tests.cart-rounding"]
        amendment, test = self.preview(*keys)
        self.assertEqual((amendment["id"], test["id"]), ("A8", "T011"))
        self.assertEqual(self.project.read(architecture), pending)
        self.assertEqual(self.project.read(tasks), original)
        # Emulate a reviewed edit after the unrelated approval, then exercise real gates.
        approved = pending.replace("| pending |", "| approved by Fixture on 2026-12-09 |")
        self.project.write(architecture, approved + (
            f"| {amendment['id']} | 2026-12-09 | {amendment['marker']} rounding clarification | "
            "Only regression coverage changes | cart | cart.total | T011 | not required (internal) |\n"))
        self.assertPasses(self.project.check("plan"))
        self.project.write(tasks, original + (
            f"\n- [ ] {test['id']} [US1] Cover rounding in tests/test_cart.py {test['marker']}\n"
            "  - Trace: component=cart; contract=cart.total-with-discount; covers=FR-002; test=component\n"))
        self.assertPasses(self.project.check("tasks"))
        repeated = self.preview(*keys, "evidence.cart-rounding")
        self.assertEqual([(r["id"], r["reuse"]) for r in repeated],
                         [("A8", True), ("T011", True), ("T012", False)])
        self.assertTrue(self.project.read(tasks).startswith(original))
        self.assertEqual(self.project.read(f"{FEATURE}/impact.json"), impact)
        self.assertEqual(self.preview(), [])

    def test_verification_is_separate_from_implementation(self):
        rows = self.preview("tests.cart", "evidence.cart", "contract.cart", "integration.cart",
                            "migration.cart", "architecture.cart")
        self.assertEqual([row["type"] for row in rows], [
            "Missing automated tests", "Acceptance evidence", "Contract verification",
            "Integration verification", "Migration and recovery verification", "Architecture reconciliation"])
        self.assertFails(self.run_helper("reconcile_plan.py", FEATURE, stdin='["implement.cart"]'),
                         "unknown gap kind")

"""Static checks of the packaged preset, extension and workflow against Spec Kit's composition rules."""

import importlib.util
import re
import subprocess
import sys
import unittest

from support import FEATURE, IMPACT, REPO, TEMPLATES, Project, WorkflowCase

PRESET = REPO / "preset"
EXTENSION = REPO / "extension"
CHECK = REPO / "extension/scripts/check.py"
CHECKLIST = REPO / "extension/scripts/checklist.py"
STRATEGIES = {"replace", "prepend", "append", "wrap", "replace-section"}
CORE_COMMANDS = {"PLAN", "TASKS", "SPECIFY", "CLARIFY", "IMPLEMENT", "CHECKLIST", "CONSTITUTION",
                 "ANALYZE", "CONVERGE"}
INSTALLED = ".specify/extensions/cc-architecture/"
# Spec Kit rewrites bare scripts/, memory/ and templates/ references in command bodies.
PROJECT_REWRITE = re.compile(
    r"""(?:(?<![.\w])(?P<parent>(?:\.\./){2,})|(?P<boundary>^|[\s`"'(\[{<=])(?P<rel>\.specify/|(?:\.?/))?)"""
    r"""(?P<target>scripts|memory|templates)/""", re.M)
EXTENSION_REWRITE = re.compile(r"""(^|[\s`"'(])(?:\./)?(scripts|templates)/""", re.M)


def load_checker():
    spec = importlib.util.spec_from_file_location("cc_check", CHECK)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def contributions():
    items, current = [], None
    for line in (PRESET / "preset.yml").read_text(encoding="utf-8").splitlines():
        match = re.match(r'^\s*-\s+type:\s*"?(\w+)"?\s*$', line)
        if match:
            current = {"type": match.group(1)}
            items.append(current)
            continue
        match = re.match(r'^\s+(name|file|strategy):\s*"?([^"\s]+)"?\s*$', line)
        if match and current is not None:
            current[match.group(1)] = match.group(2)
    return items


def extension_commands():
    text = (EXTENSION / "extension.yml").read_text(encoding="utf-8")
    return re.findall(r'^\s+- name:\s*"([^"]+)"', text, re.M), re.findall(r'^\s+file:\s*"([^"]+)"', text, re.M)


def command_files():
    return sorted(PRESET.glob("commands/*.md")) + sorted(EXTENSION.glob("commands/*.md"))


def read(path):
    return path.read_text(encoding="utf-8")


def workflow():
    text = read(REPO / "workflow/workflow.yml")
    head, _, body = text.partition("\nsteps:\n")
    inputs = re.findall(r"^  (\w+):\s*$", head.partition("\ninputs:\n")[2], re.M)
    steps = []
    for block in re.split(r"^  - id: ", body, flags=re.M)[1:]:
        name, _, rest = block.partition("\n")
        steps.append({"id": name.strip(), "text": rest,
                      "type": (re.search(r"^    type: (\w+)", rest, re.M) or [None, "command"])[1]})
    return inputs, steps


class ManifestTests(unittest.TestCase):
    def test_preset_contributions_are_declared_correctly(self):
        seen = set()
        for item in contributions():
            with self.subTest(item=item["name"]):
                self.assertTrue((PRESET / item["file"]).is_file())
                self.assertIn(item.get("strategy", "replace"), STRATEGIES)
                self.assertNotIn((item["name"], item["type"]), seen)
                seen.add((item["name"], item["type"]))
                pattern = r"[a-z0-9.-]+" if item["type"] == "command" else r"[a-z0-9-]+"
                self.assertRegex(item["name"], rf"^{pattern}$")

    def test_wrap_contributions_have_exactly_one_placeholder_and_others_none(self):
        for item in contributions():
            with self.subTest(item=item["name"]):
                count = read(PRESET / item["file"]).count("{CORE_TEMPLATE}")
                self.assertEqual(count, 1 if item.get("strategy") == "wrap" else 0)

    def test_every_lifecycle_command_is_extended_without_a_new_architecture_command(self):
        names = {item["name"] for item in contributions() if item["type"] == "command"}
        self.assertEqual(names, {f"speckit.{name}" for name in
                                 ("constitution", "specify", "plan", "tasks", "implement", "checklist",
                                  "change", "reconcile", "upgrade")})
        commands, files = extension_commands()
        self.assertEqual(sorted(commands), [f"speckit.cc-architecture.{name}" for name in
                                            ("design", "discover", "impact", "verify")])
        self.assertNotIn("speckit.architecture", commands + sorted(names))
        for file in files:
            self.assertTrue((EXTENSION / file).is_file())

    def test_versions_move_together(self):
        versions = {re.search(r'^\s+version:\s*"([^"]+)"', read(path), re.M).group(1)
                    for path in (PRESET / "preset.yml", EXTENSION / "extension.yml",
                                 REPO / "workflow/workflow.yml")}
        self.assertEqual(len(versions), 1, versions)

    def test_principles_stay_the_single_authoritative_copy(self):
        self.assertFalse((PRESET / "principles").exists())
        for name in ("cc-architecture.md", "engineering-quality.md", "ai-development.md"):
            self.assertTrue((REPO / "principles" / name).is_file())

    def test_universal_principles_are_not_duplicated_into_other_documents(self):
        bullets = []
        for path in sorted((REPO / "principles").glob("*.md")):
            for bullet in re.findall(r"^- \*\*.+?\*\*:\s*(.+?)(?=\n- \*\*|\n\n|\Z)", read(path), re.M | re.S):
                bullets.append(" ".join(bullet.split())[:70])
        self.assertGreater(len(bullets), 5)
        documents = [path for pattern in ("preset/**/*.md", "extension/**/*.md", "README.md")
                     for path in REPO.glob(pattern)]
        for path in documents:
            text = " ".join(read(path).split())
            for bullet in bullets:
                with self.subTest(path=path.name, bullet=bullet[:30]):
                    self.assertNotIn(bullet, text)


class CommandTests(unittest.TestCase):
    def test_plan_makes_component_design_a_mandatory_ordered_stage(self):
        before, _, after = read(PRESET / "commands/plan.md").partition("{CORE_TEMPLATE}")
        order = [before.index(marker) for marker in ("Stage A", "Architecture Review Gate", "Stage B")]
        self.assertEqual(order, sorted(order))
        for required in ("MUST NOT start", "--phase architecture", "__SPECKIT_COMMAND_CC-ARCHITECTURE_DESIGN__",
                         "Never skip", "pending", "Never present incomplete or failing architecture as approved"):
            self.assertIn(required, before)
        for required in ("Stage B rules", "G10", "--phase plan", "Do not redefine component responsibilities",
                         "bypass contracts"):
            self.assertIn(required, after)

    def test_stage_a_covers_every_required_activity(self):
        text = " ".join(read(EXTENSION / "commands/design.md").split()).lower()
        for required in ("Discover components", "Decompose", "Define contracts", "Analyze dependencies",
                         "Assess testability", "Record invariants", "Allocate requirements",
                         "programming-language packages, database tables, API endpoints, infrastructure",
                         "Do not assume microservices", "a single component is legitimate",
                         "inputs, outputs,", "preconditions, postconditions", "concurrency",
                         "G1", "G10", "Open issues", "never present incomplete architecture as approved",
                         "Impact analysis first", "Stay proportionate", "Do not select technologies"):
            self.assertIn(required.lower(), text)

    def test_downstream_commands_enforce_the_architecture(self):
        tasks_before, _, tasks_after = read(PRESET / "commands/tasks.md").partition("{CORE_TEMPLATE}")
        self.assertIn("--phase plan", tasks_before)
        self.assertIn("STOP", tasks_before)
        for required in ("Trace:", "component=", "contract=", "covers=", "test=", "Never modify a component"):
            self.assertIn(required, tasks_after)
        implement_before, _, implement_after = read(PRESET / "commands/implement.md").partition("{CORE_TEMPLATE}")
        self.assertIn("--phase tasks", implement_before)
        self.assertIn("STOP", implement_before)
        for required in ("Read the Component Specification", "contract", "Do not modify an unrelated component",
                         "integration tests", "never claim a test passed"):
            self.assertIn(required.lower(), implement_before.lower())
        for required in ("Architectural deviations", "Changing approved architecture", "Amendments", "`active`"):
            self.assertIn(required, implement_after)
        checklist = read(PRESET / "commands/checklist.md")
        for required in ("checklist.py", "checklists/architecture.md", "Leave every item unchecked"):
            self.assertIn(required, checklist)

    def test_specification_stays_free_of_component_design(self):
        text = read(PRESET / "commands/specify.md") + read(PRESET / "templates/spec.md")
        self.assertIn("must not prescribe internal component architecture", text)
        self.assertIn("Do not name, create or assign", text)

    def test_commands_survive_spec_kit_path_rewriting(self):
        for path in command_files() + sorted(PRESET.glob("templates/*.md")):
            for match in PROJECT_REWRITE.finditer(read(path)):
                with self.subTest(path=path.name, text=match.group(0)):
                    self.assertTrue(match.group("rel") == ".specify/", match.group(0))
        for path in sorted(EXTENSION.glob("commands/*.md")):
            self.assertIsNone(EXTENSION_REWRITE.search(read(path)), path.name)

    def test_command_tokens_name_real_commands(self):
        commands, _ = extension_commands()
        commands += [item["name"] for item in contributions() if item["type"] == "command"]
        known = CORE_COMMANDS | {name.removeprefix("speckit.").replace(".", "_").upper() for name in commands}
        for path in command_files():
            for token in re.findall(r"__SPECKIT_COMMAND_([A-Z][A-Z0-9_-]*)__", read(path)):
                with self.subTest(path=path.name, token=token):
                    self.assertIn(token, known)

    def test_installed_paths_named_in_commands_exist(self):
        for path in command_files() + sorted(PRESET.glob("templates/*.md")) + sorted(EXTENSION.glob("templates/*.md")):
            text = read(path)
            for directory, name in re.findall(rf"{re.escape(INSTALLED)}(templates|scripts|commands)/([\w.-]+)", text):
                name = name.rstrip(".")
                with self.subTest(path=path.name, target=f"{directory}/{name}"):
                    self.assertTrue((EXTENSION / directory / name).is_file())
            for name in re.findall(r"\.specify/presets/component-centric/principles/([\w.-]+)", text):
                with self.subTest(path=path.name, principle=name):
                    self.assertTrue((REPO / "principles" / name).is_file())


class TemplateTests(WorkflowCase):
    def test_templates_contain_everything_the_checker_requires(self):
        check = load_checker()
        record = read(TEMPLATES / "architecture.md")
        headings = re.findall(r"^(#{2,3}) (.+?)\s*$", re.sub(r"<!--.*?-->", "", record, flags=re.S), re.M)
        second = [title for level, title in headings if level == "##"]
        third = [title for level, title in headings if level == "###"]
        self.assertEqual(sorted(second), sorted(check.ARCHITECTURE_SECTIONS))
        for part in check.DISCOVERY_PARTS + check.DEPENDENCY_PARTS + check.TEST_PARTS + ("Principle review",):
            self.assertIn(part, third)
        for gate in check.GATE_IDS:
            self.assertRegex(record, re.compile(rf"^\| {gate} \|", re.M))
        for label in ("Gate result", "Open issues", "Approval"):
            self.assertIn(f"- **{label}**:", record)

        spec = read(TEMPLATES / "component-spec.md")
        for title, parts in check.SPEC_SECTIONS.items():
            self.assertIn(f"\n## {title}\n", spec)
            for part in parts:
                self.assertIn(f"\n### {part}\n", spec)
        self.assertIn("- **ID**:", spec)
        contract = read(TEMPLATES / "component-contract.md")
        for label in check.CONTRACT_FIELDS:
            self.assertIn(f"- **{label}**:", contract)
        self.assertIn("- **Component**:", contract)
        invariants = read(TEMPLATES / "invariants.md")
        for label in ("INV-001", "Derived from", "Verified by"):
            self.assertIn(label, invariants)
        plan = read(PRESET / "templates/plan.md")
        for part in check.TECHNICAL_PARTS:
            self.assertIn(f"\n### {part}\n", plan)
        self.assertIn("## Technical design (Stage B)", plan)

    def test_unfilled_templates_are_rejected_as_incomplete(self):
        for template, target in (("component-spec.md", "architecture/components/pricing/spec.md"),
                                 ("component-contract.md", "architecture/components/pricing/contract.md"),
                                 ("invariants.md", "architecture/invariants.md"),
                                 ("architecture.md", f"{FEATURE}/architecture.md")):
            with self.subTest(template=template):
                project = Project(self.temp / template)
                project.write(target, read(TEMPLATES / template))
                self.assertFails(project.check("architecture"), "unresolved marker 'TODO'")


class ChecklistTests(WorkflowCase):
    FORBIDDEN_LEADS = ("Verify", "Test", "Confirm", "Check")

    def run_checklist(self, *args):
        return subprocess.run([sys.executable, str(CHECKLIST), "--root", str(self.project.root),
                               "--impact", IMPACT, *args], text=True, capture_output=True)

    def test_checklist_validates_architecture_completeness_in_the_upstream_style(self):
        result = self.run_checklist()
        self.assertEqual(result.returncode, 0, result.stderr)
        items = [line for line in result.stdout.splitlines() if line.startswith("- [")]
        self.assertGreaterEqual(len(items), 20)
        headings = [line for line in result.stdout.splitlines() if line.startswith("## ")]
        self.assertEqual(len(headings), len(set(headings)))
        for number, item in enumerate(items, 1):
            with self.subTest(item=number):
                match = re.fullmatch(r"- \[ \] CHK(\d{3}) - (.+\?) \[(.+)\]", item)
                self.assertIsNotNone(match, item)
                self.assertEqual(int(match.group(1)), number)
                self.assertFalse(match.group(2).startswith(self.FORBIDDEN_LEADS))
        tagged = [item for item in items if re.search(r"\[[^\]]*(§|G\d+|Gap)[^\]]*\]$", item)]
        self.assertGreaterEqual(len(tagged) / len(items), 0.8)
        for gate in range(1, 11):
            self.assertTrue(any(f"G{gate}]" in item or f"G{gate}," in item for item in items), f"G{gate}")
        for needle in ("cart.total-with-discount", "pricing.discount", "cart -> pricing", "INV-002"):
            self.assertIn(needle, result.stdout)

    def test_checklist_is_refused_for_architecture_that_fails_the_check(self):
        self.project.edit(f"{FEATURE}/architecture.md", "- **Gate result**: passed", "- **Gate result**: failed")
        result = self.run_checklist()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("no checklist was derived", result.stderr)


class WorkflowTests(unittest.TestCase):
    def test_each_review_follows_the_deterministic_check_of_its_stage(self):
        inputs, steps = workflow()
        order = [step["id"] for step in steps]
        self.assertEqual(order, ["specify", "impact", "review-spec", "design", "check-architecture",
                                 "review-architecture", "plan", "check-plan", "review-plan", "tasks",
                                 "check-tasks", "implement", "verify", "check", "review-release"])
        by_id = {step["id"]: step for step in steps}
        for step, phase in (("check-architecture", "architecture"), ("check-plan", "plan"),
                            ("check-tasks", "tasks")):
            self.assertEqual(by_id[step]["type"], "shell")
            self.assertIn("strict: true", by_id[step]["text"])
            self.assertIn(f"--phase {phase}", by_id[step]["text"])
        for gate, check in (("review-architecture", "check-architecture"), ("review-plan", "check-plan"),
                            ("review-release", "check")):
            self.assertEqual(by_id[check]["type"], "shell")
            self.assertEqual(order[order.index(gate) - 1], check)
        gates = [step for step in steps if step["type"] == "gate"]
        self.assertEqual([gate["id"] for gate in gates],
                         ["review-spec", "review-architecture", "review-plan", "review-release"])
        for gate in gates:
            verdict = re.search(r"verdict_input: (\w+)", gate["text"]).group(1)
            self.assertIn(verdict, inputs)
            self.assertIn("on_reject: abort", gate["text"])
        self.assertIn("speckit.cc-architecture.design", by_id["design"]["text"])
        self.assertLess(order.index("design"), order.index("review-architecture"))
        self.assertLess(order.index("review-architecture"), order.index("plan"))


if __name__ == "__main__":
    unittest.main()

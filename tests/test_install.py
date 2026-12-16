"""Integration smoke test against an installed Specify CLI."""

import os
import json
import functools
import http.server
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


class InstallTest(unittest.TestCase):
    def test_upgrade_from_preset_without_new_skills(self):
        for integration, folder in (("codex", ".agents"), ("copilot", ".github")):
            with self.subTest(integration=integration):
                self.check_upgrade(integration, folder)

    def check_upgrade(self, integration, folder):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "project"
            root.mkdir()

            def specify(*args):
                result = subprocess.run([os.environ.get("SPECIFY", "specify"), *args],
                                        cwd=root, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            specify("init", "--here", "--integration", integration,
                    "--ignore-agent-tools", "--non-interactive")
            specify("extension", "add", "--dev", str(REPO / "extension"))
            archive = Path(temp) / "preset.zip"
            subprocess.run([sys.executable, str(REPO / "scripts/package_preset.py"),
                            "--zip", str(archive)], check=True)
            with zipfile.ZipFile(archive) as package:
                package.extractall(temp)
            current = Path(temp) / "preset"
            previous = Path(temp) / "previous"
            shutil.copytree(current, previous)
            shutil.rmtree(previous / "scripts")
            manifest = previous / "preset.yml"
            for name in ("upgrade", "reconcile"):
                (previous / f"commands/{name}.md").unlink()
                entry = (f'    - type: "command"\n      name: "speckit.{name}"\n'
                         f'      file: "commands/{name}.md"\n      strategy: "replace"\n')
                self.assertIn(entry, manifest.read_text())
                manifest.write_text(manifest.read_text().replace(entry, ""))
            specify("preset", "add", "--dev", str(previous))
            skills = root / folder / "skills"
            upgrade = skills / "speckit-upgrade/SKILL.md"
            reconcile = skills / "speckit-reconcile/SKILL.md"
            self.assertFalse(reconcile.exists())
            self.assertFalse(upgrade.exists())
            specify("preset", "update", "component-centric", "--dev", str(current))
            self.assertIn("Implementation changes are evidence", reconcile.read_text())
            self.assertIn("speckit-cc-architecture-verify", reconcile.read_text())
            self.assertNotIn("__SPECKIT_COMMAND_", reconcile.read_text())
            for helper in ("reconcile.py", "reconcile_plan.py"):
                self.assertTrue((root / ".specify/presets/component-centric/scripts" / helper).is_file())
            self.assertIn("specify self check", upgrade.read_text())
            self.assertIn("Architecture Review Gate", (skills / "speckit-plan/SKILL.md").read_text())

    def test_copilot_install_and_composition(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "project"

            def specify(*args):
                env = os.environ.copy()
                env["PATH"] = str(Path(temp) / "bin") + os.pathsep + env["PATH"]
                result = subprocess.run(
                    [os.environ.get("SPECIFY", "specify"), *args],
                    cwd=root if root.exists() else temp,
                    text=True, capture_output=True, env=env,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                return result.stdout

            specify("init", str(root), "--integration", "copilot",
                    "--ignore-agent-tools", "--non-interactive")
            specify("extension", "add", "--dev", str(REPO / "extension"))
            constitution = root / ".specify/memory/constitution.md"
            original_constitution = "# Existing project constitution\n\nKeep this governance.\n"
            constitution.write_text(original_constitution)
            dev_package = Path(temp) / "preset-dev"
            subprocess.run([sys.executable, str(REPO / "scripts/package_preset.py"),
                            "--dir", str(dev_package)], check=True)
            specify("preset", "add", "--dev", str(dev_package))
            specify("workflow", "add", str(REPO / "workflow"), "--dev")

            def check_constitution_installation():
                self.assertEqual(constitution.read_text(), original_constitution)
                skill = (root / ".github/skills/speckit-constitution/SKILL.md").read_text()
                self.assertIn("Component-centric constitution guidance", skill)
                self.assertIn(".specify/presets/component-centric/preset.yml", skill)
                self.assertIn("self-contained project constitution", skill)
                self.assertIn("scope, rationale and human decision", skill)
                for name in ("cc-architecture.md", "engineering-quality.md", "ai-development.md"):
                    relative = f".specify/presets/component-centric/principles/{name}"
                    self.assertIn(relative, skill)
                    self.assertEqual((root / relative).read_bytes(),
                                     (REPO / "principles" / name).read_bytes())
                self.assertEqual((root / ".specify/presets/component-centric/preset.yml").read_bytes(),
                                 (REPO / "preset/preset.yml").read_bytes())

            check_constitution_installation()
            skills = root / ".github/skills"
            for name in ("constitution", "specify", "plan", "tasks", "implement", "checklist"):
                guidance = ("Component-centric constitution guidance" if name == "constitution"
                            else "Component-centric guidance")
                self.assertIn(guidance, (skills / f"speckit-{name}/SKILL.md").read_text())
            # Wrapped commands keep the upstream instructions and put the mandatory component workflow first.
            for name, upstream, workflow_heading in (
                    ("plan", "Mandatory Post-Execution Hooks", "Component-centric plan workflow (mandatory)"),
                    ("tasks", "Task Generation Rules", "Component-centric tasks workflow (mandatory)"),
                    ("implement", "Check checklists status",
                     "Component-centric implementation workflow (mandatory)"),
                    ("checklist", "Checklist Purpose", "Component-centric checklist workflow")):
                skill = (skills / f"speckit-{name}/SKILL.md").read_text()
                self.assertNotIn("{CORE_TEMPLATE}", skill)
                self.assertIn(upstream, skill)
                self.assertLess(skill.index(workflow_heading), skill.index(upstream))
            plan = (skills / "speckit-plan/SKILL.md").read_text()
            self.assertIn("Architecture Review Gate", plan)
            self.assertLess(plan.index("Stage A"), plan.index("Stage B"))
            for name in ("design", "impact", "discover", "verify"):
                self.assertTrue((skills / f"speckit-cc-architecture-{name}/SKILL.md").is_file())
            upgrade = skills / "speckit-upgrade/SKILL.md"
            self.assertIn("specify self check", upgrade.read_text())
            change = (skills / "speckit-change/SKILL.md").read_text()
            self.assertFalse((skills / "speckit-cc-architecture-change").exists())
            self.assertNotIn("__SPECKIT_COMMAND_", change)
            for stage in ("specify", "clarify", "plan", "checklist", "tasks", "analyze"):
                self.assertIn(f"speckit-{stage}", change)
            self.assertIn("component-centric", specify("preset", "resolve", "spec-template"))
            self.assertIn("component-centric", specify("preset", "resolve", "plan-template"))
            info = specify("workflow", "info", "component-feature")
            for step in ("review-architecture", "review-release"):
                self.assertIn(step, info)
            extension = root / ".specify/extensions/cc-architecture"
            for path in ("scripts/check.py", "scripts/checklist.py", "templates/architecture.md",
                         "templates/component-spec.md", "templates/component-contract.md",
                         "templates/invariants.md"):
                self.assertTrue((extension / path).is_file(), path)

            for name in ("architecture", "specs", "src", "tests"):
                shutil.copytree(REPO / "examples/cart" / name, root / name,
                                ignore=shutil.ignore_patterns("__pycache__"))
            stub = Path(temp) / "bin" / "copilot"
            stub.parent.mkdir()
            stub.write_text("#!/bin/sh\nprintf 'stub agent\\n'\n")
            stub.chmod(0o755)
            run = json.loads(specify("workflow", "run", "component-feature",
                                     "-i", "spec=Cart discount",
                                     "-i", "impact=specs/002-cart-discount/impact.json",
                                     "--json"))
            self.assertEqual((run["status"], run["current_step_id"]), ("paused", "review-spec"))
            for verdict, next_step in (("spec_verdict", "review-architecture"),
                                       ("architecture_verdict", "review-plan"),
                                       ("plan_verdict", "review-release")):
                run = json.loads(specify("workflow", "resume", run["run_id"],
                                         "-i", f"{verdict}=approve", "--json"))
                self.assertEqual((run["status"], run["current_step_id"]), ("paused", next_step))
            run = json.loads(specify("workflow", "resume", run["run_id"],
                                     "-i", "release_verdict=approve", "--json"))
            self.assertEqual(run["status"], "completed")

            env = os.environ.copy()
            env["PATH"] = str(stub.parent) + os.pathsep + env["PATH"]
            result = subprocess.run(
                [os.environ.get("SPECIFY", "specify"), "workflow", "run",
                 "component-feature", "-i", "spec=Cart discount",
                 "-i", "impact=specs/002-cart-discount/missing.json",
                 "-i", "spec_verdict=approve", "-i", "architecture_verdict=approve",
                 "-i", "plan_verdict=approve", "--json"],
                cwd=root, env=env, text=True, capture_output=True,
            )
            run = json.loads(result.stdout)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual((run["status"], run["current_step_id"]), ("failed", "check-architecture"))

            archive = Path(temp) / "preset.zip"
            subprocess.run([sys.executable, str(REPO / "scripts/package_preset.py"),
                            "--zip", str(archive)], check=True)
            # This disposable fixture has only known preset overrides.
            specify("integration", "upgrade", "copilot", "--force")
            specify("preset", "update", "component-centric", "--dev", str(dev_package))
            check_constitution_installation()
            self.assertIn("specify self check", upgrade.read_text())
            self.assertIn("Architecture Review Gate", (skills / "speckit-plan/SKILL.md").read_text())

            specify("preset", "remove", "component-centric")
            handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=temp)
            with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    specify("preset", "add", "--from",
                            f"http://127.0.0.1:{server.server_port}/preset.zip")
                finally:
                    server.shutdown()
                    thread.join()
            check_constitution_installation()
            self.assertIn("specify self check", upgrade.read_text())
            self.assertIn("Architecture Review Gate", (skills / "speckit-plan/SKILL.md").read_text())


if __name__ == "__main__":
    unittest.main()

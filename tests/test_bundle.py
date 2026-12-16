"""Install the distribution itself, without a catalog or a running agent."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]


class BundleTest(unittest.TestCase):
    def test_local_zip(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            subprocess.run([sys.executable, ROOT / "scripts/package_bundle.py",
                            "--output", base], check=True)
            archive, = base.glob("cc-spec-kit-*.zip")
            version = archive.stem.removeprefix("cc-spec-kit-")
            with zipfile.ZipFile(archive) as package:
                self.assertIsNone(package.testzip())
                for name in ("extension/extension.yml", "preset/preset.yml", "workflow/workflow.yml"):
                    self.assertIn(f'version: "{version}"', package.read(name).decode())
            for agent, folder in (("codex", ".agents"), ("copilot", ".github")):
                project = base / agent
                project.mkdir()
                command = [sys.executable, archive, "--integration", agent]
                subprocess.run(command, cwd=project, check=True, stdout=subprocess.PIPE)
                state = project / ".specify"
                record, = json.loads((state / "bundle-records.json").read_text())["bundles"]
                self.assertEqual((record["bundle_id"], record["version"]), ("cc-spec-kit", version))
                self.assertEqual(record["installed_versions"], {
                    "extensions:cc-architecture": version, "presets:component-centric": version,
                    "workflows:component-feature": version})
                skills = project / folder / "skills"
                for name in ("upgrade", "change", "reconcile", "cc-architecture-verify"):
                    self.assertTrue((skills / f"speckit-{name}/SKILL.md").is_file())
                skill = (skills / "speckit-reconcile/SKILL.md").read_text()
                self.assertIn("name: speckit-reconcile", skill)
                prefix = "$" if agent == "codex" else "/"
                for stage in ("change", "analyze", "converge"):
                    self.assertIn(f"{prefix}speckit-{stage}", skill)
                self.assertNotIn("__SPECKIT_COMMAND_", skill)
                for name in ("reconcile.py", "reconcile_plan.py"):
                    helper = Path(".specify/presets/component-centric/scripts") / name
                    self.assertIn(str(helper), skill)
                    self.assertEqual((project / helper).read_bytes(),
                                     (ROOT / "preset/scripts" / name).read_bytes())
                subprocess.run(["git", "init", "-q"], cwd=project, check=True)
                (project / "example.txt").write_text("local change")
                output = subprocess.check_output([sys.executable, "-B",
                                                  ".specify/presets/component-centric/scripts/reconcile.py",
                                                  "--dry-run"], cwd=project)
                self.assertIn({"status": "?", "path": "example.txt"},
                              json.loads(output)["changes"]["untracked"])
                self.assertIn("Architecture Review Gate", (skills / "speckit-plan/SKILL.md").read_text())
                constitution = state / "memory/constitution.md"
                constitution.write_text("Keep project governance.")
                subprocess.run(command, cwd=project, check=True, stdout=subprocess.PIPE)
                self.assertEqual(constitution.read_text(), "Keep project governance.")
                local = state / "presets/component-centric/commands/change.md"
                local.write_text("Keep my changes.")
                result = subprocess.run(command, cwd=project, capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Existing package differs", result.stderr)
                self.assertEqual(local.read_text(), "Keep my changes.")


if __name__ == "__main__":
    unittest.main()

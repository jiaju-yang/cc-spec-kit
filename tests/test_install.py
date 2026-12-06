"""Integration smoke test against an installed Specify CLI."""

import os
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


class InstallTest(unittest.TestCase):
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
            specify("preset", "add", "--dev", str(REPO / "preset"))
            specify("workflow", "add", str(REPO / "workflow"), "--dev")
            for name in ("specify", "plan", "tasks"):
                skill = root / ".github/skills" / f"speckit-{name}" / "SKILL.md"
                self.assertIn("Component-centric guidance", skill.read_text())
            self.assertTrue((root / ".github/skills/speckit-cc-architecture-impact/SKILL.md").is_file())
            self.assertIn("component-centric", specify("preset", "resolve", "spec-template"))
            self.assertIn("review-release", specify("workflow", "info", "component-feature"))
            self.assertTrue((root / ".specify/extensions/cc-architecture/scripts/check.py").is_file())

            for name in ("architecture", "specs", "src", "tests"):
                shutil.copytree(REPO / "examples/cart" / name, root / name,
                                ignore=shutil.ignore_patterns("__pycache__"))
            stub = Path(temp) / "bin" / "copilot"
            stub.parent.mkdir()
            stub.write_text("#!/bin/sh\nprintf 'stub agent\\n'\n")
            stub.chmod(0o755)
            run = json.loads(specify("workflow", "run", "component-feature",
                                     "-i", "spec=Cart total",
                                     "-i", "impact=specs/001-cart-total/impact.json",
                                     "--json"))
            self.assertEqual((run["status"], run["current_step_id"]), ("paused", "review-spec"))
            for verdict, next_step in (("spec_verdict", "review-plan"),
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
                 "component-feature", "-i", "spec=Cart total",
                 "-i", "impact=specs/001-cart-total/missing.json",
                 "-i", "spec_verdict=approve", "-i", "plan_verdict=approve", "--json"],
                cwd=root, env=env, text=True, capture_output=True,
            )
            run = json.loads(result.stdout)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual((run["status"], run["current_step_id"]), ("failed", "check"))


if __name__ == "__main__":
    unittest.main()

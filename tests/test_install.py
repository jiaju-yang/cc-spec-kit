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
            for name in ("constitution", "specify", "plan", "tasks"):
                skill = root / ".github/skills" / f"speckit-{name}" / "SKILL.md"
                guidance = ("Component-centric constitution guidance" if name == "constitution"
                            else "Component-centric guidance")
                self.assertIn(guidance, skill.read_text())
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

            archive = Path(temp) / "preset.zip"
            subprocess.run([sys.executable, str(REPO / "scripts/package_preset.py"),
                            "--zip", str(archive)], check=True)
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


if __name__ == "__main__":
    unittest.main()

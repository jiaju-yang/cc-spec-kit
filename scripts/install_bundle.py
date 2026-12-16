"""Install the embedded packages into the current project and register the bundle."""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

STATE = Path(".specify")


def specify(*args):
    subprocess.run(["specify", *args], check=True)


def initialize(integration):
    if STATE.exists():
        info = json.loads((STATE / "integration.json").read_text())
        active = info.get("default_integration") or info.get("integration")
        if not active or (integration and integration != active):
            raise SystemExit(f"Project integration is {active!r}. Check 'specify integration list'.")
        return active
    args = ["init", "--here", "--integration", integration or "codex", "--ignore-agent-tools"]
    if not any(Path.cwd().iterdir()):
        args.append("--non-interactive")
    specify(*args)
    return integration or "codex"


def install(root):
    # CLI 1.4.8 only resolves built-ins, catalog entries and installed packages.
    # Preflight all destinations before adding any missing dependency.
    pending = []
    for kind, name in (("extension", "cc-architecture"), ("preset", "component-centric"),
                       ("workflow", "component-feature")):
        source = root / kind
        target = STATE / (kind + "s") / name
        if not target.exists():
            pending.append((kind, source))
            continue
        for path in source.rglob("*"):
            if path.is_file():
                installed = target / path.relative_to(source)
                if not installed.is_file() or installed.read_bytes() != path.read_bytes():
                    raise SystemExit(f"Existing package differs at {installed}. Review before upgrading.")
    for kind, source in pending:
        if kind == "workflow":
            specify(kind, "add", source, "--dev")
        else:
            specify(kind, "add", "--dev", source)
    specify("bundle", "install", root / "bundle.yml", "--offline")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--integration", help="Defaults to the project's integration or codex")
    args = parser.parse_args()
    if not shutil.which("specify"):
        parser.error("Install Specify CLI 1.4.8 first.")
    with tempfile.TemporaryDirectory() as temp:
        with zipfile.ZipFile(sys.argv[0]) as archive:
            archive.extractall(temp)
        active = initialize(args.integration)
        install(Path(temp))
        folder = {"codex": ".agents", "copilot": ".github"}.get(active)
        if folder:
            skill = Path(folder) / "skills/speckit-reconcile/SKILL.md"
            if not skill.is_file() or "component-centric/scripts/reconcile.py" not in skill.read_text():
                raise SystemExit(f"Missing or stale {skill}. Review overrides and reapply the packaged preset.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Installation stopped: {exc}")

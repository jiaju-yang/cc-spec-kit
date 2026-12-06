#!/usr/bin/env python3
"""Check explicitly declared component metadata, not source-code semantics."""

import argparse
import json
import re
import sys
from pathlib import Path


class Invalid(Exception):
    pass


def fail(message):
    raise Invalid(message)


def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            fail(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path):
    try:
        with path.open(encoding="utf-8") as stream:
            return json.load(stream, object_pairs_hook=pairs,
                             parse_constant=lambda value: fail(f"invalid JSON constant: {value}"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        fail(f"cannot read {path}: {exc}")


def mapping(value, label):
    if not isinstance(value, dict):
        fail(f"{label} must be an object")
    return value


def text(value, label):
    if not isinstance(value, str) or not value.strip():
        fail(f"{label} must be a non-empty string")
    return value


def identifier(value, label):
    value = text(value, label)
    if not re.fullmatch(r"[a-z][a-z0-9-]*", value):
        fail(f"{label} must be a lowercase, hyphenated identifier")
    return value


def array(value, label, nonempty=False):
    if not isinstance(value, list) or (nonempty and not value):
        fail(f"{label} must be {'a non-empty' if nonempty else 'an'} array")
    return value


def ids(value, label):
    result = [identifier(item, label) for item in array(value, label)]
    if len(result) != len(set(result)):
        fail(f"{label} contains duplicates")
    return result


def project_path(root, value, label, directory=False):
    value = text(value, label)
    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        fail(f"{label} must be a project-relative path without '..': {value}")
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root):
        fail(f"{label} escapes project root: {value}")
    if directory:
        if not resolved.is_dir():
            fail(f"{label} is not a directory: {value}")
    else:
        if not resolved.is_file():
            fail(f"{label} is not a file: {value}")
        if resolved.stat().st_size == 0:
            fail(f"{label} is empty: {value}")
    return resolved


def check(root, impact_path):
    registry_path = project_path(root, "architecture/registry.json", "registry")
    registry = mapping(read_json(registry_path), "registry")
    if type(registry.get("version")) is not int or registry["version"] != 1:
        fail("registry.version must be 1")
    project_path(root, registry.get("invariants"), "registry.invariants")
    components = array(registry.get("components"), "registry.components", nonempty=True)
    by_id = {}
    for index, value in enumerate(components):
        item = mapping(value, f"component {index}")
        name = identifier(item.get("id"), "component.id")
        if name in by_id:
            fail(f"duplicate component: {name}")
        project_path(root, item.get("path"), f"{name}.path", directory=True)
        project_path(root, item.get("spec"), f"{name}.spec")
        project_path(root, item.get("contract"), f"{name}.contract")
        by_id[name] = ids(item.get("dependencies"), f"{name}.dependencies")

    policy = mapping(registry.get("dependency_policy"), "dependency_policy")
    allowed = mapping(policy.get("allowed"), "dependency_policy.allowed")
    if set(allowed) != set(by_id):
        fail("dependency_policy.allowed must contain exactly the registered component IDs")
    for name, dependencies in by_id.items():
        permitted = ids(allowed[name], f"allowed.{name}")
        for target in permitted + dependencies:
            if target not in by_id:
                fail(f"{name} references unknown component {target}")
            if target == name:
                fail(f"{name} cannot depend on itself")
        for target in dependencies:
            if target not in permitted:
                fail(f"dependency {name} -> {target} is not allowed")

    visited, visiting = set(), set()

    def visit(name):
        if name in visiting:
            fail(f"declared dependency cycle involving {name}")
        if name in visited:
            return
        visiting.add(name)
        for target in by_id[name]:
            visit(target)
        visiting.remove(name)
        visited.add(name)

    for name in by_id:
        visit(name)

    impact = mapping(read_json(project_path(root, impact_path, "impact")), "impact")
    if type(impact.get("version")) is not int or impact["version"] != 1:
        fail("impact.version must be 1")
    text(impact.get("feature"), "impact.feature")
    text(impact.get("summary"), "impact.summary")
    unknowns = array(impact.get("unknowns"), "impact.unknowns")
    if unknowns:
        fail("impact contains unresolved unknowns; review and resolve them before passing")
    affected = array(impact.get("components"), "impact.components", nonempty=True)
    seen = set()
    for value in affected:
        item = mapping(value, "impact component")
        name = identifier(item.get("id"), "impact component.id")
        if name not in by_id:
            fail(f"impact references unknown component {name}")
        if name in seen:
            fail(f"duplicate impact component: {name}")
        seen.add(name)
        text(item.get("change"), f"impact.{name}.change")
        evidence = array(item.get("evidence"), f"impact.{name}.evidence", nonempty=True)
        for path in evidence:
            project_path(root, path, f"impact.{name}.evidence")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="Project root")
    parser.add_argument("--impact", required=True, help="Project-relative feature impact JSON")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"ERROR: project root is not a directory: {root}", file=sys.stderr)
        return 1
    try:
        check(root, args.impact)
    except (Invalid, OSError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print("PASS: declared architecture metadata is consistent.")
    print("UNVERIFIED: actual dependencies, impact completeness, behavior and approvals require separate evidence and review.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

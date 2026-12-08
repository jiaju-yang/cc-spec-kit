#!/usr/bin/env python3
"""Check declared component architecture artifacts, not source-code semantics."""

import argparse
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

PHASES = ("architecture", "plan", "tasks", "verify")
STATUSES = ("active", "planned")
CHANGES = ("new", "boundary-change", "contract-change", "internal", "consumer", "removed")
APPROVAL_CHANGES = ("new", "boundary-change", "contract-change", "removed")
CONTRACT_CHANGES = ("new", "changed", "removed")
EDGE_CHANGES = ("add", "remove")
RELATIONS = ("preserved", "introduced", "changed")
GATE_IDS = tuple(f"G{number}" for number in range(1, 11))
GATE_NOT_APPLICABLE = ("G5", "G6", "G9")
RESULTS = ("pass", "fail", "pending", "n/a")
PRINCIPLE_RESULTS = ("pass", "n/a", "exception")
TEST_LEVELS = ("component", "contract", "integration")
TRACE_KEYS = ("component", "contract", "covers", "test")

ARCHITECTURE_SECTIONS = (
    "Requirement allocation", "Component discovery", "Component decomposition",
    "Contract changes", "Dependency analysis", "Invariants", "Test strategy",
    "Architecture Review Gate", "Amendments",
)
DISCOVERY_PARTS = ("Responsibilities identified", "Candidates considered", "Boundary justification")
DEPENDENCY_PARTS = ("Dependency changes", "Allowed and forbidden interactions",
                    "Cycle analysis", "Graph")
TEST_PARTS = ("Component and contract tests", "Integration tests")
SPEC_SECTIONS = {
    "Purpose": (), "Responsibilities": (),
    "Scope": ("Owns", "Does not own"),
    "Domain concepts": (), "Requirements": (),
    "Dependencies": ("Component dependencies", "External dependencies"),
    "Testability": ("Component tests", "Contract tests", "Test boundaries",
                    "Isolation and test doubles", "Integration tests"),
}
CONTRACT_FIELDS = (
    "Inputs", "Outputs", "Preconditions", "Postconditions", "Errors and failure behavior",
    "Data ownership", "Interaction", "Consistency and atomicity", "Concurrency",
)
TECHNICAL_PARTS = (
    "Technology selection", "Component implementation strategy", "Data and persistence",
    "API and integration", "Infrastructure and deployment", "Configuration and secrets",
    "Observability", "Security", "Migration and compatibility", "Architecture consistency",
)

COMMENT = re.compile(r"<!--.*?-->", re.S)
FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FIELD = re.compile(r"^\s*[-*]\s+\*\*(.+?)\*\*\s*:?\s*(.*)$")
UNRESOLVED = re.compile(r"\bTODO\b|\bTBD\b|NEEDS CLARIFICATION")
CONTRACT_ID = re.compile(r"[a-z][a-z0-9-]*\.[a-z][a-z0-9-]*")
CONTRACT_REF = re.compile(r"`([a-z][a-z0-9-]*)\.([a-z][a-z0-9-]*)`")
ENTRY_HEADING = re.compile(r"^([a-z][a-z0-9-]*):\s+(\S.*)$")
FUNCTIONAL = (re.compile(r"^\s*[-*+]\s+\*\*((?:FR|SC)-\d+)\*\*\s*[:.\-–—]?\s*(\S.*)$"),
              re.compile(r"^\s*[-*+]\s+((?:FR|SC)-\d+)\s*[:.\-–—]\s*(\S.*)$"))
EDGE = re.compile(r"([a-z][a-z0-9-]*)\s*(?:->|→)\s*([a-z][a-z0-9-]*)")
APPROVED = re.compile(r"^approved by (.+?) on (\d{4}-\d{2}-\d{2})$", re.I)
NOT_REQUIRED = re.compile(r"^not required\s*\((.+)\)$", re.I)
TASK = re.compile(r"^\s*[-*]\s+\[([ xX])\]\s+(T\d+)\b\s*(.*)$")
TRACE = re.compile(r"^\s+[-*]\s+Trace:\s*(.*)$", re.I)
LABEL = re.compile(r"^\[(P|US\d+)\]\s*")
PATH_TOKEN = re.compile(r"(?<![\w./-])((?:[\w.-]+/)+[\w.-]*)")
EMPTY_VALUES = {"none", "n/a", "-", "—", "–"}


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


def read_text(path):
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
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


def project_path(root, value, label, directory=False, exists=True):
    value = text(value, label)
    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        fail(f"{label} must be a project-relative path without '..': {value}")
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root):
        fail(f"{label} escapes project root: {value}")
    if not exists:
        return resolved
    if directory:
        if not resolved.is_dir():
            fail(f"{label} is not a directory: {value}")
    else:
        if not resolved.is_file():
            fail(f"{label} is not a file: {value}")
        if resolved.stat().st_size == 0:
            fail(f"{label} is empty: {value}")
    return resolved


# ---------------------------------------------------------------- registry

class Registry:
    def __init__(self, components, invariants):
        self.components = components
        self.invariants = invariants


def load_registry(root):
    registry_path = project_path(root, "architecture/registry.json", "registry")
    registry = mapping(read_json(registry_path), "registry")
    if type(registry.get("version")) is not int or registry["version"] != 1:
        fail("registry.version must be 1")
    invariants = project_path(root, registry.get("invariants"), "registry.invariants")
    components = array(registry.get("components"), "registry.components", nonempty=True)
    found = {}
    for index, value in enumerate(components):
        item = mapping(value, f"component {index}")
        name = identifier(item.get("id"), "component.id")
        if name in found:
            fail(f"duplicate component: {name}")
        status = item.get("status", "active")
        if status not in STATUSES:
            fail(f"{name}.status must be one of: {', '.join(STATUSES)}")
        project_path(root, item.get("path"), f"{name}.path", directory=True, exists=status == "active")
        found[name] = {
            "status": status,
            "path": Path(item["path"]).as_posix().rstrip("/"),
            "spec": project_path(root, item.get("spec"), f"{name}.spec"),
            "contract": project_path(root, item.get("contract"), f"{name}.contract"),
            "dependencies": ids(item.get("dependencies"), f"{name}.dependencies"),
        }

    policy = mapping(registry.get("dependency_policy"), "dependency_policy")
    allowed = mapping(policy.get("allowed"), "dependency_policy.allowed")
    if set(allowed) != set(found):
        fail("dependency_policy.allowed must contain exactly the registered component IDs")
    for name, info in found.items():
        permitted = ids(allowed[name], f"allowed.{name}")
        for target in permitted + info["dependencies"]:
            if target not in found:
                fail(f"{name} references unknown component {target}")
            if target == name:
                fail(f"{name} cannot depend on itself")
        for target in info["dependencies"]:
            if target not in permitted:
                fail(f"dependency {name} -> {target} is not allowed")
        info["allowed"] = permitted
        info["forbidden"] = []

    forbidden = mapping(policy.get("forbidden", {}), "dependency_policy.forbidden")
    for name, targets in forbidden.items():
        if name not in found:
            fail(f"dependency_policy.forbidden references unknown component {name}")
        found[name]["forbidden"] = ids(targets, f"forbidden.{name}")
        for target in found[name]["forbidden"]:
            if target not in found:
                fail(f"{name} references unknown component {target}")
            if target == name:
                fail(f"{name} cannot depend on itself")
            if target in found[name]["dependencies"]:
                fail(f"dependency {name} -> {target} is forbidden")
            if target in found[name]["allowed"]:
                fail(f"dependency {name} -> {target} is both allowed and forbidden")

    visited, visiting = set(), set()

    def visit(name):
        if name in visiting:
            fail(f"declared dependency cycle involving {name}")
        if name in visited:
            return
        visiting.add(name)
        for target in found[name]["dependencies"]:
            visit(target)
        visiting.remove(name)
        visited.add(name)

    for name in found:
        visit(name)
    return Registry(found, invariants)


def graph(registry):
    """Render declared (solid) and allowed-but-undeclared (dotted) dependencies as Mermaid."""
    def node(name):
        return name.replace("-", "_")

    lines = ["graph TD"]
    for name, info in registry.components.items():
        suffix = " (planned)" if info["status"] == "planned" else ""
        lines.append(f'  {node(name)}["{name}{suffix}"]')
    for name, info in registry.components.items():
        lines += [f"  {node(name)} --> {node(target)}" for target in info["dependencies"]]
        lines += [f"  {node(name)} -.-> {node(target)}" for target in info["allowed"]
                  if target not in info["dependencies"]]
    for name, info in registry.components.items():
        lines += [f"  %% forbidden: {name} -> {target}" for target in info["forbidden"]]
    return "\n".join(lines)


# ----------------------------------------------------------------- impact

def load_impact(root, impact_path, registry, strict, problems):
    path = project_path(root, impact_path, "impact")
    impact = mapping(read_json(path), "impact")
    if type(impact.get("version")) is not int or impact["version"] != 1:
        fail("impact.version must be 1")
    text(impact.get("feature"), "impact.feature")
    text(impact.get("summary"), "impact.summary")
    unknowns = array(impact.get("unknowns"), "impact.unknowns")
    if unknowns:
        if strict:
            fail("impact contains unresolved unknowns; review and resolve them before passing")
        problems.note(f"impact records {len(unknowns)} unknown(s); resolve them before the verify phase")
    affected = array(impact.get("components"), "impact.components", nonempty=True)
    seen = []
    for value in affected:
        item = mapping(value, "impact component")
        name = identifier(item.get("id"), "impact component.id")
        if name not in registry.components:
            fail(f"impact references unknown component {name}")
        if name in seen:
            fail(f"duplicate impact component: {name}")
        seen.append(name)
        text(item.get("change"), f"impact.{name}.change")
        evidence = array(item.get("evidence"), f"impact.{name}.evidence", nonempty=strict)
        for evidence_path in evidence:
            project_path(root, evidence_path, f"impact.{name}.evidence", exists=strict)
        if strict and registry.components[name]["status"] != "active":
            fail(f"impact component {name} is still planned; set its registry status to active "
                 "once it is implemented")
    return path, seen


# --------------------------------------------------------------- markdown

def normalize(title):
    return " ".join(re.sub(r"[`*_]", "", title).split()).lower()


def plain(value):
    return re.sub(r"^[`*_\s]+|[`*_\s]+$", "", value or "")


def blank(value):
    return not re.sub(r"[\s\-—–_*`|:.]", "", value or "")


def empty(value):
    """No content, or a bare none/n/a: required statements need substance ('N/A — <reason>' is fine)."""
    return blank(value) or " ".join(plain(value).split()).rstrip(".").lower() in EMPTY_VALUES


def listing(cell):
    parts = [plain(part) for part in re.split(r"[,;]", cell or "")]
    return [part for part in parts if part and part.lower() not in EMPTY_VALUES]


def natural(item):
    return [int(part) if index % 2 else part for index, part in enumerate(re.split(r"([0-9]+)", item))]


class Section:
    def __init__(self, doc, level, title, start, end):
        self.doc, self.level, self.title, self.start, self.end = doc, level, title, start, end

    @property
    def lines(self):
        return self.doc.lines[self.start + 1:self.end]

    @property
    def own(self):
        stop = next((head[2] for head in self.doc.heads if self.start < head[2] < self.end), self.end)
        return self.doc.lines[self.start + 1:stop]

    def text(self):
        return "\n".join(self.lines).strip()

    def own_text(self):
        return "\n".join(self.own).strip()

    def find(self, title, level=None):
        return self.doc.find(title, level or self.level + 1, within=self)


class Doc:
    def __init__(self, source):
        self.text = COMMENT.sub("", source)
        self.lines = self.text.splitlines()
        self.heads = []
        fenced = False
        for number, line in enumerate(self.lines):
            if FENCE.match(line):
                fenced = not fenced
            elif not fenced:
                match = HEADING.match(line)
                if match:
                    self.heads.append((len(match.group(1)), match.group(2).strip(), number))

    def sections(self, level, within=None):
        found = []
        for index, (head_level, title, start) in enumerate(self.heads):
            if head_level != level or (within and not within.start < start < within.end):
                continue
            end = next((s for l, _, s in self.heads[index + 1:] if l <= level), len(self.lines))
            found.append(Section(self, level, title, start, end))
        return found

    def find(self, title, level, within=None):
        wanted = normalize(title)
        return next((s for s in self.sections(level, within) if normalize(s.title) == wanted), None)

    def preamble(self):
        stop = next((start for level, _, start in self.heads if level == 2), len(self.lines))
        return self.lines[:stop]


def cells(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    return [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", line)]


def is_separator(line):
    stripped = line.strip()
    return "|" in stripped and "-" in stripped and set(stripped) <= set("|:- ")


def read_table(lines):
    for index in range(len(lines) - 1):
        if lines[index].lstrip().startswith("|") and is_separator(lines[index + 1]):
            header = [normalize(cell) for cell in cells(lines[index])]
            rows = []
            for line in lines[index + 2:]:
                if not line.lstrip().startswith("|"):
                    break
                rows.append(cells(line))
            return header, rows
    return None


def fields(lines):
    found, current = {}, None
    for line in lines:
        match = FIELD.match(line)
        if match:
            current = normalize(match.group(1)).rstrip(":")
            found[current] = match.group(2).strip()
        elif current and line.strip() and line[:1].isspace():
            found[current] = f"{found[current]} {line.strip()}".strip()
        else:
            current = None
    return found


def fenced_block(lines, language):
    inside, block = False, []
    for line in lines:
        if not inside and re.match(rf"^\s*```\s*{language}\s*$", line):
            inside = True
        elif inside and FENCE.match(line):
            return "\n".join(block)
        elif inside:
            block.append(line)
    return None


class Problems:
    def __init__(self):
        self.errors, self.notes = [], []

    def error(self, where, message):
        self.errors.append(f"{where}: {message}")

    def note(self, message):
        self.notes.append(message)


def unresolved(where, source, problems):
    hit = UNRESOLVED.search(COMMENT.sub("", source))
    if hit:
        problems.error(where, f"unresolved marker '{hit.group(0)}'; complete the content or write "
                              "'N/A — <reason>'")


def table_rows(lines, required, where, problems):
    found = read_table(lines)
    if found is None:
        problems.error(where, "a table is required")
        return None
    header, rows = found
    missing = [column for column in required if column not in header]
    if missing:
        problems.error(where, f"table is missing column(s): {', '.join(missing)}")
        return None
    result = []
    for row in rows:
        if len(row) != len(header):
            problems.error(where, f"malformed table row: {' | '.join(row)}")
        else:
            result.append(dict(zip(header, row)))
    return result


def rows_or_none(section, required, where, problems):
    """Rows of the section's table, [] for 'None — reason', or None when the section is unusable."""
    if section is None:
        return None
    if read_table(section.own) is None:
        if re.match(r"(?i)^none\b", section.own_text()):
            return []
        problems.error(where, "provide a table or 'None — <reason>'")
        return None
    return table_rows(section.own, required, where, problems)


def parse_requirements(source):
    """Map requirement item IDs (FR-###, SC-###, US#-AS#) to their full statements, wrapped lines included."""
    items, story, scenarios, current = {}, None, False, None
    for line in COMMENT.sub("", source).splitlines():
        heading = HEADING.match(line)
        if heading:
            match = re.match(r"User Story\s+(\d+)\b", heading.group(2))
            story, scenarios, current = (int(match.group(1)) if match else None), False, None
            continue
        for pattern in FUNCTIONAL:
            match = pattern.match(line)
            if match:
                current = match.group(1)
                items[current] = match.group(2).strip()
                break
        else:
            scenario = re.match(r"^\s*(\d+)\.\s+(\S.*)$", line) if story and scenarios else None
            if story and "Acceptance Scenarios" in line:
                scenarios, current = True, None
            elif scenario:
                current = f"US{story}-AS{scenario.group(1)}"
                items[current] = scenario.group(2).strip()
            elif current and line.strip() and line[:1].isspace():
                items[current] += " " + line.strip()
            else:
                current = None
                if line.strip() == "---":
                    scenarios = False
    return items


def revision(statement):
    return hashlib.sha256(" ".join(statement.split()).encode("utf-8")).hexdigest()[:8]


def parse_invariants(source):
    found, current = {}, None
    for line in COMMENT.sub("", source).splitlines():
        match = re.match(r"^[-*]\s+\*\*(INV-\d{3,})\*\*\s*:?\s*(.*)$", line)
        if match:
            current = match.group(1)
            if current in found:
                found[current]["duplicate"] = True
            else:
                found[current] = {"statement": match.group(2).strip(), "derived": "", "verified": ""}
        elif current and line.strip():
            part = re.match(r"^\s*[-*]\s+(derived from|verified by)\s*:\s*(.*)$", line, re.I)
            if part:
                key = "derived" if part.group(1).lower() == "derived from" else "verified"
                found[current][key] = part.group(2).strip()
            elif not line[:1].isspace():
                current = None
    return found


def principle_names(directory):
    names = []
    for path in sorted(directory.glob("*.md")):
        names += re.findall(r"^-\s+\*\*(.+?)\*\*\s*:", read_text(path), re.M)
    return names


def entry_id(title):
    match = ENTRY_HEADING.match(re.sub(r"[`*]", "", title).strip())
    return match.group(1) if match else None


# ----------------------------------------------------------------- context

class Context:
    def __init__(self, root, registry, impact_ids, feature, phase, principles, problems):
        self.root, self.registry, self.impact_ids = root, registry, impact_ids
        self.feature, self.phase, self.principles, self.problems = feature, phase, principles, problems
        spec = feature / "spec.md"
        self.requirements = parse_requirements(read_text(spec)) if spec.is_file() else {}
        self._contracts = {}

    def rel(self, path):
        try:
            return Path(path).resolve().relative_to(self.root).as_posix()
        except ValueError:
            return str(path)

    def contracts(self, name):
        """Contract entries (entry ID -> fields) of a registered component; empty for legacy files."""
        if name not in self._contracts:
            entries = self._contracts[name] = {}
            if name in self.registry.components:
                doc = Doc(read_text(self.registry.components[name]["contract"]))
                for section in doc.sections(2):
                    entry = entry_id(section.title)
                    if entry and entry not in entries:
                        entries[entry] = fields(section.lines)
        return self._contracts[name]

    def contract_problem(self, value, components=None):
        """Describe why '<component>.<entry>' is not a usable contract reference, or return None."""
        if not CONTRACT_ID.fullmatch(value):
            return f"'{value}' is not a contract ID of the form <component-id>.<entry-id>"
        component, _, entry = value.partition(".")
        if component not in self.registry.components:
            return f"contract {value} belongs to unknown component {component}"
        if entry not in self.contracts(component):
            return (f"contract {value} is not defined in "
                    f"{self.rel(self.registry.components[component]['contract'])} "
                    "(each entry is a '## <entry-id>: <title>' section)")
        if components is not None and component not in components:
            return f"contract {value} belongs to {component}, which is not listed with it"
        return None


# ------------------------------------------------------ component documents

def check_sections(doc, structure, where, problems):
    for title, parts in structure.items():
        section = doc.find(title, 2)
        if section is None:
            problems.error(where, f"missing section '## {title}'")
        elif not parts:
            if blank(section.own_text()):
                problems.error(where, f"section '## {title}' is empty")
        else:
            for part in parts:
                sub = section.find(part, 3)
                if sub is None:
                    problems.error(where, f"missing section '### {part}' under '## {title}'")
                elif blank(sub.own_text()):
                    problems.error(where, f"section '### {part}' is empty")


def check_component_spec(ctx, name):
    info = ctx.registry.components[name]
    where = ctx.rel(info["spec"])
    doc = Doc(read_text(info["spec"]))
    unresolved(where, doc.text, ctx.problems)
    if plain(fields(doc.preamble()).get("id", "")) != name:
        ctx.problems.error(where, f"the '- **ID**: `{name}`' line is missing or differs from the registry")
    check_sections(doc, SPEC_SECTIONS, where, ctx.problems)
    section = doc.find("Dependencies", 2)
    sub = section.find("Component dependencies", 3) if section else None
    if sub is None:
        return
    body, declared = sub.own_text(), set(info["dependencies"])
    cited = set(CONTRACT_REF.findall(body))
    if not declared and not re.match(r"(?i)^none\b", body):
        ctx.problems.error(where, "the registry declares no dependencies; write 'None' under "
                                  "'### Component dependencies'")
    for dependency in sorted(declared - {component for component, _ in cited}):
        ctx.problems.error(where, f"dependency {name} -> {dependency} cites no contract entry of "
                                  f"{dependency}; components depend on contracts, not internals")
    for component, entry in sorted(cited):
        if component not in declared:
            ctx.problems.error(where, f"cites contract {component}.{entry} but {component} is not a "
                                      "declared dependency in the registry")
        elif entry not in ctx.contracts(component):
            ctx.problems.error(where, f"cites unknown contract {component}.{entry}")


def check_component_contract(ctx, name):
    info = ctx.registry.components[name]
    where = ctx.rel(info["contract"])
    doc = Doc(read_text(info["contract"]))
    unresolved(where, doc.text, ctx.problems)
    if plain(fields(doc.preamble()).get("component", "")) != name:
        ctx.problems.error(where, f"the '- **Component**: `{name}`' line is missing or differs from the "
                                  "registry")
    seen = set()
    for section in doc.sections(2):
        entry = entry_id(section.title)
        if not entry:
            continue
        if entry in seen:
            ctx.problems.error(where, f"duplicate contract entry '{entry}'")
        seen.add(entry)
        values = fields(section.lines)
        for label in CONTRACT_FIELDS:
            if blank(values.get(normalize(label), "")):
                ctx.problems.error(where, f"contract {name}.{entry} lacks '{label}' "
                                          "(write 'N/A — <reason>' if it does not apply)")
    if not seen:
        ctx.problems.error(where, "no contract entries; define each as a '## <entry-id>: <title>' section")


def check_invariants_file(ctx):
    where = ctx.rel(ctx.registry.invariants)
    source = read_text(ctx.registry.invariants)
    unresolved(where, source, ctx.problems)
    found = parse_invariants(source)
    if not found:
        ctx.problems.error(where, "no invariants with IDs; record each as '- **INV-001**: <statement>' with "
                                  "'Derived from' and 'Verified by' sub-bullets (see templates/invariants.md)")
    for invariant, values in found.items():
        if values.get("duplicate"):
            ctx.problems.error(where, f"duplicate invariant {invariant}")
        for label, key in (("a statement", "statement"), ("'Derived from'", "derived"),
                           ("'Verified by'", "verified")):
            if blank(values[key]):
                ctx.problems.error(where, f"invariant {invariant} lacks {label}")
    return found


# ------------------------------------------------- feature architecture record

def check_allocation(ctx, doc, where):
    here = f"{where} › Requirement allocation"
    section = doc.find("Requirement allocation", 2)
    rows = []
    if section:
        rows = table_rows(section.own, ("item", "rev", "components", "contracts", "planned tests"),
                          here, ctx.problems) or []
    allocation, drift = {}, []
    for row in rows:
        item = plain(row["item"]).upper()
        if item in allocation:
            ctx.problems.error(here, f"{item} is allocated twice")
            continue
        components, contracts = listing(row["components"]), listing(row["contracts"])
        allocation[item] = {"components": components, "contracts": contracts}
        if item not in ctx.requirements:
            ctx.problems.error(here, f"{item} is not in spec.md; the requirement was removed or renamed. Run "
                                     "impact analysis and record an Amendment that removes the row")
            continue
        current = revision(ctx.requirements[item])
        if plain(row["rev"]).lower() != current:
            drift.append((item, plain(row["rev"]).lower(), current))
        for component in components:
            if component not in ctx.registry.components:
                ctx.problems.error(here, f"{item}: unknown component {component}")
        if not components and blank(row.get("notes", "")):
            ctx.problems.error(here, f"{item} has no component; justify that in Notes")
        for contract in contracts:
            problem = ctx.contract_problem(contract, components)
            if problem:
                ctx.problems.error(here, f"{item}: {problem}")
        if empty(row["planned tests"]):
            ctx.problems.error(here, f"{item} has no planned tests")
    if not ctx.requirements:
        ctx.problems.error(where, "spec.md is missing or defines no functional requirements or acceptance "
                                  "scenarios (FR-###, US#-AS#); the architecture traces to them")
    missing = sorted((item for item in ctx.requirements
                      if not item.startswith("SC-") and item not in allocation), key=natural)
    if missing:
        ctx.problems.error(here, f"not allocated to a component: {', '.join(missing)}")
    if drift:
        report_drift(ctx, here, drift, allocation)
    return allocation


def trace_tasks(ctx):
    path = ctx.feature / "tasks.md"
    try:
        return parse_tasks(read_text(path)) if path.is_file() else []
    except Invalid:
        return []


def report_drift(ctx, where, drift, allocation):
    changed = {item for item, _, _ in drift}
    components = sorted({c for item in changed for c in allocation[item]["components"]})
    contracts = sorted({k for item in changed for k in allocation[item]["contracts"]})
    tasks = [task["id"] for task in trace_tasks(ctx)
             if changed & {item.upper() for item in task["trace"].get("covers", [])}]
    revisions = ", ".join(f"{item} ({old or 'none'} -> {new})" for item, old, new in drift)
    ctx.problems.error(
        where,
        f"requirements changed since the architecture was allocated: {revisions}. Impact analysis is "
        f"required before relying on the approved architecture. Affected components: "
        f"{', '.join(components) or 'none'}; contracts: {', '.join(contracts) or 'none'}; tasks: "
        f"{', '.join(tasks) or 'none'}. Record an Amendment, update the row's Rev (see --requirements) "
        "and re-evaluate the affected gate items")


def check_discovery(ctx, doc, where):
    section = doc.find("Component discovery", 2)
    for part in DISCOVERY_PARTS:
        sub = section.find(part, 3) if section else None
        if sub is None:
            ctx.problems.error(where, f"missing section '### {part}' under '## Component discovery'")
        elif blank(sub.own_text()):
            ctx.problems.error(where, f"section '### {part}' is empty")


def check_decomposition(ctx, doc, where):
    here = f"{where} › Component decomposition"
    section = doc.find("Component decomposition", 2)
    rows = table_rows(section.own, ("component", "change", "rationale"), here, ctx.problems) or []
    changes = {}
    for row in rows:
        name, change = plain(row["component"]), plain(row["change"]).lower()
        if change not in CHANGES:
            ctx.problems.error(here, f"{name}: change must be one of {', '.join(CHANGES)}")
        elif name in changes:
            ctx.problems.error(here, f"{name} appears twice")
        elif change == "removed" and name in ctx.registry.components:
            ctx.problems.error(here, f"{name} is marked removed but is still in the registry")
        elif change != "removed" and name not in ctx.registry.components:
            ctx.problems.error(here, f"unknown component {name}")
        else:
            changes[name] = change
            if empty(row["rationale"]):
                ctx.problems.error(here, f"{name} has no rationale")
            info = ctx.registry.components.get(name)
            if change == "internal" and info and info["status"] == "planned":
                ctx.problems.error(here, f"{name} is planned in the registry and has no implementation yet, "
                                         "so it cannot be an 'internal' change; mark it new or contract-change")
    scope = {name for name, change in changes.items() if change not in ("consumer", "removed")}
    for name in sorted(set(ctx.impact_ids) - scope):
        ctx.problems.error(here, f"impact.json lists {name} but it is not a changed component here")
    for name in sorted(scope - set(ctx.impact_ids)):
        ctx.problems.error(here, f"{name} is changed here but missing from impact.json")
    return changes


def check_contract_changes(ctx, doc, where, changes):
    here = f"{where} › Contract changes"
    rows = rows_or_none(doc.find("Contract changes", 2), ("contract", "change", "compatibility"),
                        here, ctx.problems) or []
    touched, result = set(), []
    for row in rows:
        contract, change = plain(row["contract"]), plain(row["change"]).lower()
        component = contract.partition(".")[0]
        touched.add(component)
        result.append((contract, change))
        if change not in CONTRACT_CHANGES:
            ctx.problems.error(here, f"{contract}: change must be one of {', '.join(CONTRACT_CHANGES)}")
        elif change != "removed":
            problem = ctx.contract_problem(contract)
            if problem:
                ctx.problems.error(here, problem)
        if empty(row["compatibility"]):
            ctx.problems.error(here, f"{contract} has no compatibility statement")
        if changes.get(component) not in APPROVAL_CHANGES:
            ctx.problems.error(here, f"{contract} changes but component {component} is not marked "
                                     f"{' or '.join(APPROVAL_CHANGES)} in the decomposition")
    for name, change in changes.items():
        if change in ("new", "contract-change") and name not in touched:
            ctx.problems.error(here, f"{name} is {change} but no contract change is listed for it")
        if change == "new":
            for entry in sorted(ctx.contracts(name)):
                if (f"{name}.{entry}", "new") not in result:
                    ctx.problems.error(here, f"new component {name} defines contract {name}.{entry}; list it "
                                             "as new under 'Contract changes'")
    return result


def check_dependencies(ctx, doc, where, changes):
    here = f"{where} › Dependency analysis"
    section = doc.find("Dependency analysis", 2)
    added, removed = [], []
    if section is None:
        return added, removed
    for part in DEPENDENCY_PARTS:
        if section.find(part, 3) is None:
            ctx.problems.error(here, f"missing section '### {part}'")
    for part in DEPENDENCY_PARTS[1:3]:
        sub = section.find(part, 3)
        if sub is not None and blank(sub.own_text()):
            ctx.problems.error(here, f"section '### {part}' is empty")
    scope = {name for name, change in changes.items() if change not in ("consumer", "removed")}
    rows = rows_or_none(section.find("Dependency changes", 3), ("from", "to", "change", "contracts"),
                        f"{here} › Dependency changes", ctx.problems) or []
    for row in rows:
        source, target, change = plain(row["from"]), plain(row["to"]), plain(row["change"]).lower()
        edge = f"{source} -> {target}"
        declared = target in ctx.registry.components.get(source, {}).get("dependencies", [])
        if change not in EDGE_CHANGES:
            ctx.problems.error(here, f"{edge}: change must be one of {', '.join(EDGE_CHANGES)}")
        elif change == "add":
            added.append((source, target))
            if source not in scope:
                ctx.problems.error(here, f"{edge}: the depending component {source} must be a changed "
                                         "component")
            if not declared:
                ctx.problems.error(here, f"{edge} is listed as added but the registry does not declare it")
            contracts = listing(row["contracts"])
            if not contracts:
                ctx.problems.error(here, f"{edge} cites no contract; components depend on contracts")
            for contract in contracts:
                problem = ctx.contract_problem(contract, [target])
                if problem:
                    ctx.problems.error(here, f"{edge}: {problem}")
        else:
            removed.append((source, target))
            if declared:
                ctx.problems.error(here, f"{edge} is listed as removed but the registry still declares it")
    for name, change in changes.items():
        if change == "new":
            for target in ctx.registry.components[name]["dependencies"]:
                if (name, target) not in added:
                    ctx.problems.error(here, f"new component {name} depends on {target}; list "
                                             f"{name} -> {target} under '### Dependency changes'")
            for source, info in ctx.registry.components.items():
                if name in info["dependencies"] and (source, name) not in added:
                    ctx.problems.error(here, f"{source} depends on new component {name}; list "
                                             f"{source} -> {name} under '### Dependency changes'")
    graph_section = section.find("Graph", 3)
    block = fenced_block(graph_section.own, "mermaid") if graph_section else None
    if graph_section is not None and (not block or blank(block)):
        ctx.problems.error(here, "'### Graph' needs a non-empty ```mermaid block (generate it with --graph)")
    elif block:
        shown = scope | {name for edge in added + removed for name in edge}
        for name in sorted(shown & set(ctx.registry.components)):
            if name not in block and name.replace("-", "_") not in block:
                ctx.problems.error(here, f"the graph does not show component {name}")
    return added, removed


def check_invariant_references(ctx, doc, where, known):
    here = f"{where} › Invariants"
    rows = rows_or_none(doc.find("Invariants", 2), ("invariant", "relation", "notes"), here,
                        ctx.problems) or []
    for row in rows:
        invariant, relation = plain(row["invariant"]).upper(), plain(row["relation"]).lower()
        if relation not in RELATIONS:
            ctx.problems.error(here, f"{invariant}: relation must be one of {', '.join(RELATIONS)}")
        if invariant not in known:
            ctx.problems.error(here, f"{invariant} is not defined in {ctx.rel(ctx.registry.invariants)}")


def check_test_strategy(ctx, doc, where, changes, added):
    here = f"{where} › Test strategy"
    section = doc.find("Test strategy", 2)
    for part in TEST_PARTS:
        if section is None or section.find(part, 3) is None:
            ctx.problems.error(here, f"missing section '### {part}'")
    if section is None:
        return
    sub = section.find(TEST_PARTS[0], 3)
    if sub:
        rows = table_rows(sub.own, ("component", "plan"), f"{here} › {TEST_PARTS[0]}", ctx.problems) or []
        planned = {plain(row["component"]) for row in rows if not empty(row["plan"])}
        for name, change in sorted(changes.items()):
            if change not in ("consumer", "removed") and name not in planned:
                ctx.problems.error(here, f"no component/contract test plan for {name}")
    sub = section.find(TEST_PARTS[1], 3)
    if sub:
        rows = rows_or_none(sub, ("dependency", "plan"), f"{here} › {TEST_PARTS[1]}", ctx.problems) or []
        planned = set()
        for row in rows:
            match = EDGE.search(row["dependency"])
            if match and not empty(row["plan"]):
                planned.add(match.groups())
        for source, target in added:
            if (source, target) not in planned:
                ctx.problems.error(here, f"no integration test plan for the new dependency "
                                         f"{source} -> {target}")


def parse_approval(value):
    value = " ".join(plain(value).split()).rstrip(".")
    if value.lower() == "pending":
        return "pending"
    match = APPROVED.match(value)
    if match:
        try:
            datetime.date.fromisoformat(match.group(2))
        except ValueError:
            return None
        return "approved"
    return "not-required" if NOT_REQUIRED.match(value) else None


def check_gate(ctx, doc, where, changes, edges):
    here = f"{where} › Architecture Review Gate"
    section = doc.find("Architecture Review Gate", 2)
    if section is None:
        return None
    rows = table_rows(section.own, ("id", "criterion", "result", "evidence"), here, ctx.problems) or []
    results = {}
    for row in rows:
        gate, result = plain(row["id"]).upper(), plain(row["result"]).lower()
        if gate in results:
            ctx.problems.error(here, f"{gate} appears twice")
        results[gate] = result
        if result not in RESULTS:
            ctx.problems.error(here, f"{gate}: result must be one of {', '.join(RESULTS)}")
        elif result == "n/a" and gate in GATE_IDS and gate not in GATE_NOT_APPLICABLE:
            ctx.problems.error(here, f"{gate} always applies; it cannot be n/a")
        elif result == "pending" and gate != "G10":
            ctx.problems.error(here, f"{gate} must be evaluated; only G10 may be pending, until Stage B ends")
        if empty(row["evidence"]):
            ctx.problems.error(here, f"{gate} has no evidence")
    for gate in GATE_IDS:
        if gate not in results:
            ctx.problems.error(here, f"gate row {gate} is missing")
    exceptions = check_principle_review(ctx, section, here)

    values = fields(section.lines)
    outcome = plain(values.get("gate result", "")).lower()
    issues = plain(values.get("open issues", ""))
    failing = sorted((gate for gate, result in results.items() if result == "fail"), key=natural)
    if outcome not in ("passed", "failed"):
        ctx.problems.error(here, "'- **Gate result**: passed | failed' is missing")
    elif outcome == "passed" and failing:
        ctx.problems.error(here, f"the gate is recorded as passed but {', '.join(failing)} failed")
    elif outcome == "failed" or failing:
        ctx.problems.error(here, f"the Architecture Review Gate has not passed (failing: "
                                 f"{', '.join(failing) or 'see Open issues'}; open issues: {issues or 'none'}). "
                                 "Resolve them before technical design")
    if outcome == "passed" and not re.match(r"(?i)^none\b", issues):
        ctx.problems.error(here, "the gate is recorded as passed but 'Open issues' is not 'none'")
    if outcome == "passed" and ctx.phase != "architecture" and results.get("G10") != "pass":
        ctx.problems.error(here, "G10 (technical design consistent with the architecture) must be pass "
                                 "once Stage B is complete")

    reasons = [f"{name} is {change}" for name, change in sorted(changes.items()) if change in APPROVAL_CHANGES]
    reasons += [f"dependency {source} -> {target} added" for source, target in edges[0]]
    reasons += [f"dependency {source} -> {target} removed" for source, target in edges[1]]
    reasons += [f"principle exception: {name}" for name in exceptions]
    return approval_state(ctx, here, values.get("approval", ""), reasons, outcome)


def check_principle_review(ctx, section, here):
    sub = section.find("Principle review", 3)
    if sub is None:
        ctx.problems.error(here, "missing section '### Principle review'")
        return []
    rows = table_rows(sub.own, ("principle", "result", "evidence"), f"{here} › Principle review",
                      ctx.problems) or []
    seen, exceptions = {}, []
    for row in rows:
        name, result = normalize(row["principle"]), plain(row["result"]).lower()
        seen[name] = result
        if result not in PRINCIPLE_RESULTS:
            ctx.problems.error(here, f"principle '{plain(row['principle'])}': result must be one of "
                                     f"{', '.join(PRINCIPLE_RESULTS)}")
        elif result == "exception":
            exceptions.append(plain(row["principle"]))
        if empty(row["evidence"]):
            ctx.problems.error(here, f"principle '{plain(row['principle'])}' has no evidence")
    if ctx.principles is None:
        ctx.problems.note("principle coverage was not verified: no principles directory found "
                          "(see --principles)")
    else:
        missing = [name for name in ctx.principles if normalize(name) not in seen]
        if missing:
            ctx.problems.error(here, "principle review lacks: " + "; ".join(missing))
    return exceptions


def approval_state(ctx, here, value, reasons, outcome):
    state = parse_approval(value)
    if state is None:
        ctx.problems.error(here, "'- **Approval**: pending | approved by <name> on YYYY-MM-DD | "
                                 "not required (<reason>)' is missing or malformed")
    elif state == "not-required" and reasons:
        ctx.problems.error(here, "human approval is required (" + "; ".join(reasons) + "); "
                                 "'not required' is not allowed")
    elif state == "approved" and outcome != "passed":
        ctx.problems.error(here, "approval is recorded but the gate has not passed")
    elif state == "pending":
        if ctx.phase == "architecture":
            ctx.problems.note("human approval of the architecture is pending; technical design (Stage B) "
                              "must not start until it is recorded")
        else:
            ctx.problems.error(here, "approval is still pending; technical design and later stages "
                                     "require recorded human approval of the architecture")
    return state


def check_amendments(ctx, doc, where):
    here = f"{where} › Amendments"
    columns = ("id", "date", "trigger", "impact analysis", "components", "contracts", "tasks and tests",
               "approval")
    rows = rows_or_none(doc.find("Amendments", 2), columns, here, ctx.problems) or []
    seen = set()
    for row in rows:
        amendment = plain(row["id"]).upper()
        if not re.fullmatch(r"A\d+", amendment) or amendment in seen:
            ctx.problems.error(here, f"amendment ID '{amendment}' must be unique and look like A1")
        seen.add(amendment)
        try:
            datetime.date.fromisoformat(plain(row["date"]))
        except ValueError:
            ctx.problems.error(here, f"{amendment}: date must be YYYY-MM-DD")
        for column in ("trigger", "impact analysis", "tasks and tests"):
            if empty(row[column]):
                ctx.problems.error(here, f"{amendment} has no {column}")
        for component in listing(row["components"]):
            if component not in ctx.registry.components:
                ctx.problems.error(here, f"{amendment}: unknown component {component}")
        for contract in listing(row["contracts"]):
            if not CONTRACT_ID.fullmatch(contract):
                ctx.problems.error(here, f"{amendment}: '{contract}' is not a contract ID")
        state = parse_approval(row["approval"])
        if state is None:
            ctx.problems.error(here, f"{amendment}: approval must be pending, 'approved by <name> on "
                                     "YYYY-MM-DD' or 'not required (<reason>)'")
        elif state == "pending" and ctx.phase != "architecture":
            ctx.problems.error(here, f"{amendment} is still pending approval")
    return bool(rows)


def check_architecture(ctx):
    path = ctx.feature / "architecture.md"
    where = ctx.rel(path)
    if not path.is_file():
        ctx.problems.error(where, "missing. Stage A (Architecture Design) of /speckit-plan must produce it, "
                                  "using templates/architecture.md, before any technical design")
        return None
    doc = Doc(read_text(path))
    unresolved(where, doc.text, ctx.problems)
    structure = [title for title in ARCHITECTURE_SECTIONS if doc.find(title, 2) is None]
    for title in structure:
        ctx.problems.error(where, f"missing section '## {title}'")
    if structure:
        return None
    allocation = check_allocation(ctx, doc, where)
    check_discovery(ctx, doc, where)
    changes = check_decomposition(ctx, doc, where)
    contract_changes = check_contract_changes(ctx, doc, where, changes)
    edges = check_dependencies(ctx, doc, where, changes)
    known = check_invariants_file(ctx)
    check_invariant_references(ctx, doc, where, known)
    check_test_strategy(ctx, doc, where, changes, edges[0])
    approval = check_gate(ctx, doc, where, changes, edges)
    amended = check_amendments(ctx, doc, where)
    for name, change in sorted(changes.items()):
        if change not in ("consumer", "removed"):
            check_component_spec(ctx, name)
            check_component_contract(ctx, name)
    return {"allocation": allocation, "changes": changes, "contract_changes": contract_changes,
            "added": edges[0], "approval": approval, "amended": amended, "doc": doc}


# ------------------------------------------------------------------ plan

def technical_design(ctx, doc, where, report):
    """Return (section, complete) for '## Technical design (Stage B)'; report gaps when asked."""
    section = doc.find("Technical design (Stage B)", 2)
    if section is None:
        if report:
            ctx.problems.error(where, "missing section '## Technical design (Stage B)' "
                                      "(see the plan template)")
        return None, False
    complete = not UNRESOLVED.search(section.text())
    for part in TECHNICAL_PARTS:
        sub = section.find(part, 3)
        if sub is None or blank(sub.own_text()):
            complete = False
            if report:
                ctx.problems.error(where, f"section '### {part}' under '## Technical design (Stage B)' is "
                                          f"{'missing' if sub is None else 'empty'} (write 'N/A — <reason>' "
                                          "if it does not apply)")
    return section, complete


def check_plan(ctx, arch):
    path = ctx.feature / "plan.md"
    where = ctx.rel(path)
    if not path.is_file():
        ctx.problems.error(where, "missing. Technical design (Stage B) of /speckit-plan has not been recorded")
        return
    doc = Doc(read_text(path))
    unresolved(where, doc.text, ctx.problems)
    section, _ = technical_design(ctx, doc, where, report=True)
    sub = section.find("Component implementation strategy", 3) if section else None
    if sub is None or arch is None:
        return
    rows = table_rows(sub.own, ("component", "approach", "contract compliance"),
                      f"{where} › Component implementation strategy", ctx.problems) or []
    covered = {plain(row["component"]) for row in rows
               if not empty(row["approach"]) and not empty(row["contract compliance"])}
    for name, change in sorted(arch["changes"].items()):
        if change not in ("consumer", "removed") and name not in covered:
            ctx.problems.error(where, f"'### Component implementation strategy' lacks an approach and "
                                      f"contract compliance statement for {name}")


def check_stage_order(ctx, arch):
    """Technical design must not be recorded before the architecture is approved."""
    path = ctx.feature / "plan.md"
    if arch is None or not path.is_file() or arch["amended"] or arch["approval"] not in (None, "pending"):
        return
    _, complete = technical_design(ctx, Doc(read_text(path)), ctx.rel(path), report=False)
    if complete:
        ctx.problems.error(ctx.rel(path), "technical design (Stage B) is already filled in but the "
                                          "architecture approval is pending; Stage B must start only after "
                                          "the Architecture Review Gate is approved")


# ----------------------------------------------------------------- tasks

def parse_trace(value, task):
    found = {}
    for part in value.split(";"):
        if not part.strip():
            continue
        key, separator, rest = part.partition("=")
        key = key.strip().lower()
        if not separator or key not in TRACE_KEYS:
            fail(f"task {task}: Trace entries must be key=value with key in {', '.join(TRACE_KEYS)}: "
                 f"'{part.strip()}'")
        if key in found:
            fail(f"task {task}: Trace repeats '{key}'")
        found[key] = [plain(item) for item in rest.split(",") if plain(item)]
    return found


def parse_tasks(source):
    """Parse task lines and their Trace lines; HTML comments and fenced code are not tasks."""
    tasks, current, fenced = [], None, False
    for line in COMMENT.sub("", source).splitlines():
        if FENCE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        if HEADING.match(line):
            current = None
            continue
        match = TASK.match(line)
        if match:
            body, labels = match.group(3), []
            while LABEL.match(body):
                labels.append(LABEL.match(body).group(1))
                body = body[LABEL.match(body).end():]
            current = {"id": match.group(2), "text": body, "trace": None,
                       "story": next((label for label in labels if label.startswith("US")), None)}
            tasks.append(current)
            continue
        match = TRACE.match(line)
        if match and current is not None and current["trace"] is None:
            current["trace"] = parse_trace(match.group(1), current["id"])
    for task in tasks:
        task["has_trace"] = task["trace"] is not None
        task["trace"] = task["trace"] or {}
    return tasks


def check_tasks(ctx, arch):
    path = ctx.feature / "tasks.md"
    where = ctx.rel(path)
    if not path.is_file():
        ctx.problems.error(where, "missing. Run /speckit-tasks after the plan is complete")
        return
    try:
        tasks = parse_tasks(read_text(path))
    except Invalid as exc:
        ctx.problems.error(where, str(exc))
        return
    if not tasks:
        ctx.problems.error(where, "no tasks found ('- [ ] T001 ...')")
        return
    seen = set()
    for task in tasks:
        if task["id"] in seen:
            ctx.problems.error(where, f"duplicate task ID {task['id']}")
        seen.add(task["id"])
        check_task(ctx, arch, task, where)
    if arch is not None:
        check_task_coverage(ctx, arch, tasks, where)


def check_task(ctx, arch, task, where):
    trace, name = task["trace"], f"task {task['id']}"
    components, contracts = trace.get("component", []), trace.get("contract", [])
    if task["story"] and not task["has_trace"]:
        ctx.problems.error(where, f"{name} ({task['story']}) has no '- Trace: component=...; contract=...; "
                                  "covers=...' line")
    for component in components:
        if component not in ctx.registry.components:
            ctx.problems.error(where, f"{name}: unknown component {component}")
    if task["has_trace"]:
        if not components:
            ctx.problems.error(where, f"{name}: Trace lacks component")
        if not contracts:
            ctx.problems.error(where, f"{name}: Trace lacks contract (use 'internal' for work that touches "
                                      "no contract)")
        if task["story"] and not trace.get("covers"):
            ctx.problems.error(where, f"{name}: Trace lacks covers (requirement or acceptance IDs)")
        named = [contract for contract in contracts if contract != "internal"]
        if "internal" in contracts and named:
            ctx.problems.error(where, f"{name}: 'internal' cannot be combined with other contracts")
        if contracts == ["internal"] and len(components) > 1:
            ctx.problems.error(where, f"{name} spans {', '.join(components)} but cites no contract; "
                                      "cross-component tasks must name the contracts involved")
        for contract in named:
            problem = ctx.contract_problem(contract, components)
            if problem:
                ctx.problems.error(where, f"{name}: {problem}")
        level = trace.get("test", [])
        if level and (len(level) != 1 or level[0] not in TEST_LEVELS):
            ctx.problems.error(where, f"{name}: test must be one of {', '.join(TEST_LEVELS)}")
        for item in trace.get("covers", []) if arch is not None else []:
            row = arch["allocation"].get(item.upper())
            if row is None:
                ctx.problems.error(where, f"{name}: {item} is not in the requirement allocation")
            elif row["components"] and components and not set(row["components"]) & set(components):
                ctx.problems.error(where, f"{name}: covers {item}, which is allocated to "
                                          f"{', '.join(row['components'])}, not {', '.join(components)}")
    for token in PATH_TOKEN.findall(task["text"]):
        token = token.rstrip(".,;:)")
        for component, info in ctx.registry.components.items():
            inside = token.rstrip("/") == info["path"] or token.startswith(info["path"] + "/")
            if inside and component not in components:
                ctx.problems.error(where, f"{name} changes {token}, which belongs to component "
                                          f"{component}, but its Trace does not list {component}")


def check_task_coverage(ctx, arch, tasks, where):
    covered = {item.upper() for task in tasks for item in task["trace"].get("covers", [])}
    for item in sorted(arch["allocation"], key=natural):
        if arch["allocation"][item]["components"] and item not in covered:
            ctx.problems.error(where, f"no task covers {item}")
    tests = {level: [task["trace"] for task in tasks if task["trace"].get("test") == [level]]
             for level in TEST_LEVELS}
    for name, change in sorted(arch["changes"].items()):
        if change not in ("consumer", "removed") and not any(
                name in trace.get("component", []) for trace in tests["component"]):
            ctx.problems.error(where, f"no component test task (Trace test=component) for {name}")
    for contract, change in arch["contract_changes"]:
        if change != "removed" and not any(contract in trace.get("contract", []) for trace in tests["contract"]):
            ctx.problems.error(where, f"no contract test task (Trace test=contract) for {contract}")
    for source, target in arch["added"]:
        if not any({source, target} <= set(trace.get("component", [])) for trace in tests["integration"]):
            ctx.problems.error(where, f"no integration test task (Trace test=integration) naming both "
                                      f"{source} and {target}")


# ------------------------------------------------------------- checklist

def checklist(root, impact_path, principles):
    """Derive reviewer-owned, requirement-quality checklist items from the architecture record."""
    problems = Problems()
    registry = load_registry(root)
    path, impact_ids = load_impact(root, impact_path, registry, False, problems)
    ctx = Context(root, registry, impact_ids, path.parent, "architecture", principles, problems)
    arch = check_architecture(ctx)
    if arch is None:
        fail("architecture.md is missing or lacks required sections; complete Stage A of /speckit-plan first")
    doc = arch["doc"]
    title = next((re.sub(r"^Architecture Design:\s*", "", t) for level, t, _ in doc.heads if level == 1),
                 path.parent.name)
    gate = doc.find("Architecture Review Gate", 2)
    criteria = {plain(row["id"]).upper(): row["criterion"].strip()
                for row in table_rows(gate.own, ("id", "criterion", "result", "evidence"), "", Problems()) or []}
    scope = sorted(name for name, change in arch["changes"].items() if change not in ("consumer", "removed"))
    items = []

    def add(category, question, tags):
        items.append((category, f"{question} [{tags}]"))

    for gate_id in GATE_IDS:
        add("Gate Evidence", f"Is the evidence for \"{criteria.get(gate_id, gate_id)}\" specific, verifiable and "
            "consistent with the allocation, specifications and contracts?",
            f"Clarity, Architecture §Architecture Review Gate, {gate_id}")
    allocated = sorted(arch["allocation"], key=natural)
    add("Requirement Allocation", f"Is each of the {len(allocated)} requirement items ({', '.join(allocated)}) "
        "allocated to an owning component with the contracts and planned tests that satisfy it?",
        "Completeness, Architecture §Requirement allocation, G1")
    add("Requirement Allocation", "Are responsibilities implied by domain entities, business rules and external "
        "integrations considered, not only those named in functional requirements?",
        "Coverage, Architecture §Component discovery, G1")
    for name in scope:
        add("Components", f"Does the specification of {name} state one cohesive purpose, what it owns and what it "
            "does not own?", "Completeness, Component spec §Purpose, §Scope, G2, G3")
        add("Components", f"Does the Testability section of {name} define component tests, contract tests, test "
            "boundaries and test doubles without needing the complete system?",
            "Completeness, Component spec §Testability, G8")
        for entry in sorted(ctx.contracts(name)):
            add("Contracts", f"Does contract {name}.{entry} specify inputs, outputs, preconditions, postconditions, "
                "error and failure behavior, data ownership, interaction, consistency, atomicity and concurrency "
                "as observable behavior?", "Completeness, Component contract, G4, G9")
    edges = [(name, target) for name in scope for target in registry.components[name]["dependencies"]]
    for source, target in edges:
        add("Dependencies", f"Is the dependency {source} -> {target} allowed by the dependency policy, justified by "
            "the contract it relies on and covered by an integration test plan?",
            "Consistency, Architecture §Dependency analysis, G5, G6, G8")
    if not edges:
        add("Dependencies", "Is the absence of component dependencies justified, with potential cycles considered?",
            "Coverage, Architecture §Cycle analysis, G6")
    invariants = rows_or_none(doc.find("Invariants", 2), ("invariant", "relation", "notes"), "", Problems()) or []
    for row in invariants:
        add("Invariants and Principles", f"Is invariant {plain(row['invariant']).upper()} traceable to a principle, "
            "contract or requirement and does it name how it is verified?",
            "Traceability, Architecture §Invariants, G7")
    count = f" ({len(principles)})" if principles else ""
    add("Invariants and Principles", f"Is each universal principle{count} evaluated with evidence, and is every "
        "exception recorded with scope, rationale and a human decision?",
        "Completeness, Architecture §Principle review, G7")
    add("Invariants and Principles", "Do the constitution's architecture constraints agree with the universal "
        "principles without weakening them?", "Consistency, Constitution, G7")
    add("Failure and Consistency", "Are data integrity, atomicity, concurrency and failure isolation expectations "
        "defined for every interaction that crosses a component boundary?",
        "Coverage, Component contract, Architecture §Dependency analysis, G9")
    add("Technical Design and Change", "Does the technical design avoid redefining component responsibilities or "
        "bypassing component contracts?", "Consistency, Plan §Technical design, G10")
    add("Technical Design and Change", "Is human approval recorded wherever a component, contract or dependency "
        "changed, with its scope stated?", "Completeness, Architecture §Architecture Review Gate")
    add("Technical Design and Change", "Are requirement changes after approval handled by documented impact "
        "analysis covering components, contracts, dependencies, tests and tasks?",
        "Coverage, Architecture §Amendments")

    lines = [f"# Architecture Requirements Quality Checklist: {title}", "",
             "**Purpose**: Unit tests for the architecture documentation of this feature: are components, "
             "contracts, dependencies, invariants and the test strategy complete, clear, consistent and "
             "traceable to the requirements and the project constitution?", "",
             f"**Created**: {datetime.date.today().isoformat()}", "",
             "**Feature**: [architecture.md](../architecture.md)", "",
             "> Reviewer-owned. `[x]` means the reviewer determined the criterion is satisfied by the written "
             "architecture; it does not mean implementation work is complete. Items start unchecked. Each `G#` "
             "tag names the Architecture Review Gate row the item supports."]
    category = None
    for number, (heading, item) in enumerate(items, 1):
        if heading != category:
            category = heading
            lines += ["", f"## {heading}", ""]
        lines.append(f"- [ ] CHK{number:03d} - {item}")
    return "\n".join(lines)


# ------------------------------------------------------------------ main

def check(root, impact_path, phase, principles):
    problems = Problems()
    registry = load_registry(root)
    path, impact_ids = load_impact(root, impact_path, registry, phase == "verify", problems)
    ctx = Context(root, registry, impact_ids, path.parent, phase, principles, problems)
    arch = check_architecture(ctx)
    check_stage_order(ctx, arch)
    if phase != "architecture":
        check_plan(ctx, arch)
    if phase in ("tasks", "verify"):
        check_tasks(ctx, arch)
    return problems


def requirements_report(root, impact_path):
    spec = project_path(root, impact_path, "impact").parent / "spec.md"
    if not spec.is_file():
        fail(f"missing feature specification: {spec.relative_to(root).as_posix()}")
    items = parse_requirements(read_text(spec))
    if not items:
        fail("spec.md defines no requirement items (FR-###, SC-###, US#-AS#)")
    return "\n".join(f"{item}\t{revision(items[item])}\t{' '.join(items[item].split())}"
                     for item in sorted(items, key=natural))


def load_principles(root, value):
    directory = Path(value).resolve() if value else root / ".specify/presets/component-centric/principles"
    if not directory.is_dir():
        if value:
            fail(f"principles directory not found: {value}")
        return None
    names = principle_names(directory)
    if not names:
        fail(f"no principles found in {directory}")
    return names


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="Project root")
    parser.add_argument("--impact", help="Project-relative feature impact JSON")
    parser.add_argument("--phase", choices=PHASES, default="verify",
                        help="How far to check: architecture (after Stage A), plan (after Stage B), "
                             "tasks, or verify (everything; the default)")
    parser.add_argument("--principles", help="Directory with the universal principle files (default: "
                        ".specify/presets/component-centric/principles when present)")
    parser.add_argument("--graph", action="store_true", help="Print the registry dependency graph as Mermaid")
    parser.add_argument("--requirements", action="store_true",
                        help="Print the feature's requirement items with their revisions")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"ERROR: project root is not a directory: {root}", file=sys.stderr)
        return 1
    if not args.graph and not args.impact:
        parser.error("--impact is required unless --graph is used")
    try:
        if args.graph:
            print(graph(load_registry(root)))
            return 0
        if args.requirements:
            print(requirements_report(root, args.impact))
            return 0
        problems = check(root, args.impact, args.phase, load_principles(root, args.principles))
    except (Invalid, OSError, RecursionError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if problems.errors:
        for error in problems.errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"PASS (phase: {args.phase}): declared architecture metadata is consistent.")
    for note in problems.notes:
        print(f"NOTE: {note}")
    print("UNVERIFIED: actual dependencies, impact completeness, behavior, contract semantics, test results "
          "and the authenticity of approvals require separate evidence and review.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

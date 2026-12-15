# Component-Centric Spec Kit

A reusable, non-fork integration for [GitHub Spec Kit](https://github.com/github/spec-kit).
A **feature** is a delivery unit; a **component** is a persistent architectural
unit. Component design is a **mandatory part of `/speckit-plan`**: the plan runs
Architecture Design and an Architecture Review Gate before any technical design.
The preset extends Spec Kit's specify, plan, tasks, implement and checklist
commands; the extension adds the design, discovery, impact and verification
skills, the artifact templates and a deterministic checker; the workflow
connects them with human review gates.

## Status and boundaries

Early prototype, tested locally with Specify CLI **1.4.8**, Python 3.11 and
Copilot's skills layout. The example is a hand-built, working feature slice, not
evidence that an agent ran the full workflow; the approval recorded in it is an
explicit illustrative stamp, not a real review. The package is not published to
a Spec Kit catalog. Other Spec Kit versions, operating systems, agents and
automated AI workflow dispatch have not been verified. CI configuration is
provided but has not necessarily run on GitHub. The 0.3 changes are covered by
the unit, scenario and static tests below; the install smoke test
(`tests/test_install.py`, which needs Specify CLI 1.4.8) was updated for them but
has not been run against the CLI. Generation of a real feature from the composed
templates by an agent has not been verified either: the upstream feature
generator uses shell indirect expansion, which the test environment does not
execute.

Instructions and human reviews are **advisory**; the checker is deterministic
but narrow. It verifies the declared structure, consistency and traceability
described below. It does not inspect imports, establish complete impact coverage,
execute tests, validate contract semantics or authenticate an approval, and its
success explicitly reports these as unverified. A human owns significant business
or architecture decisions and high-risk approvals; the AI supplies design,
implementation and evidence.

## Install

Prerequisites: Git, Python 3.11+, [uv](https://docs.astral.sh/uv/), and a
supported coding agent. Install the tested upstream CLI and review this
repository and the release assets before installing:

```sh
uv tool install --from 'git+https://github.com/github/spec-kit.git@v1.4.8' specify-cli
```

In a new directory, initialize Spec Kit; for an existing project consult the
[upstream existing-project guide](https://github.github.io/spec-kit/how-to/existing-projects.html)
and review any merge/overwrite prompts. Then, from the project root:

```sh
specify init --here --integration copilot
specify extension add cc-architecture --from https://github.com/jiaju-yang/cc-spec-kit/releases/download/v0.4.0/extension.zip
specify preset add --from https://github.com/jiaju-yang/cc-spec-kit/releases/download/v0.4.0/preset.zip
specify workflow add component-feature --from https://github.com/jiaju-yang/cc-spec-kit/releases/download/v0.4.0/workflow.zip
```

Skip `specify init` if already initialized. The release includes `SHA256SUMS`
for independent integrity checks; direct URL installs do not consult a catalog
or verify these hashes automatically. Follow upstream removal/update
instructions to upgrade.
Install the extension before the preset; its dependency is advisory in Spec
Kit, not automatically installed. In other agent integrations use their
documented command syntax. The generic integration does not register preset
command overrides. Inspect installed artifacts and review package code before
running them.

For development, clone the repository and build a preset directory at a path
that does not yet exist. From the project root:

```sh
python3 /path/to/cc-spec-kit/scripts/package_preset.py --dir /tmp/cc-spec-kit-preset
specify extension add --dev /path/to/cc-spec-kit/extension
specify preset add --dev /tmp/cc-spec-kit-preset
specify workflow add /path/to/cc-spec-kit/workflow --dev
```

The raw `preset/` directory alone lacks the root principles and must not be
installed directly. These commands copy files; they do not watch the clone.

## Upgrade an existing project

The development preset adds `/speckit-upgrade`. To bootstrap from v0.4.0,
build the development preset as above, review local overrides and back up the
installed preset. From the consumer project run
`specify preset update component-centric --dev /tmp/cc-spec-kit-preset`
with the existing `--priority` if customized.

- `/speckit-upgrade` or `/speckit-upgrade --check` reports available versions,
  compatibility, local edits and architecture checks without applying changes.
- `/speckit-upgrade --apply` also upgrades the shared Specify CLI when needed,
  refreshes the active integration and updates installed cc-spec-kit packages.
  The agent backs up affected files and checks generated overrides before replacing
  them. Unresolved conflicts stop the upgrade.

## Project constitution

The root [`principles/`](principles) directory is the authoritative source for
the universal component architecture, engineering quality and AI development
principles. The preset packages copies for use without a network connection.
The appended `/speckit-constitution` guidance directs the agent to read the
installed copies under `.specify/presets/component-centric/principles/`.
Run it after installing the preset to create or review and update
`.specify/memory/constitution.md` with the project team. It asks for a
self-contained snapshot of the universal principles, the source and preset
version, and the project's own constraints. Document any approved exception
with its scope and rationale. Review the generated result: agent instructions
alone cannot guarantee completeness or compliance.
Installing the preset alone does **not** rewrite an existing constitution.
An existing project constitution does not change automatically when a preset
is upgraded; update it deliberately through the command and review. Retain
project-specific governance and resolve conflicts explicitly. Adopt boundaries
incrementally in existing systems; the guidance is not an enforcement mechanism.

The project constitution describes principles and project constraints;
`architecture/invariants.md` records system-specific properties. Component
specs describe responsibilities, while contracts describe external promises.

For a future release, build the preset archive from the same authoritative
files with `python3 scripts/package_preset.py --zip /tmp/preset.zip` (the output
must not exist). Do not zip `preset/` alone. Set a distinct preset version for
each release; development builds may change without a version change, so record
the source revision separately when reproducibility matters.

## Mandatory component design in `/speckit-plan`

`/speckit-plan` runs two sequential stages. There is no separate architecture
command: Architecture Design is part of the plan, and no technical plan, task
list or implementation proceeds without a reviewed Component Architecture.

1. **Stage A: Architecture Design.** The plan runs `/speckit-cc-architecture-design`
   (or follows its instructions) before anything else; you can also run it
   directly. The agent
   - *discovers* components from requirements, user stories, domain entities and
     rules, system responsibilities, external integrations and the existing
     architecture, never from packages, tables, endpoints, infrastructure or
     layers, and without assuming microservices;
   - *decomposes* each component (ID, name, purpose, responsibilities, scope,
     what it owns and does not own, domain concepts, related requirements,
     external dependencies); one component is legitimate when justified;
   - *defines contracts* as observable behavior: inputs, outputs, preconditions,
     postconditions, errors and failure behavior, data ownership, interaction,
     consistency and atomicity, concurrency;
   - *analyzes dependencies*: direction, allowed and forbidden edges, cycles and
     a Mermaid graph (`check.py --graph`);
   - *plans testability*: independent component tests, contract tests, test
     boundaries, test doubles and integration tests for every dependency;
   - *records invariants* derived from the universal principles, which it cites
     by name and never restates.
2. **Architecture Review Gate.** `architecture.md` carries ten gate rows with
   evidence: G1 responsibilities considered, G2 boundaries justified, G3 every
   component has a responsibility, G4 contracts sufficiently specified, G5 valid
   dependency directions, G6 no cycles or forbidden dependencies, G7 universal
   principles respected, G8 independent testability, G9 integrity, atomicity,
   concurrency and failure isolation, G10 technical design consistent with the
   architecture. A principle review row exists for every principle in the
   installed principle files. A failed row or open issue blocks the plan until it
   is resolved; incomplete architecture is never marked approved. Human approval
   is required when a component is new, split, merged or removed or its contract
   changes, when a dependency is added or removed, or when a principle exception
   is recorded.
3. **Stage B: Technical design**, only after the gate passed and the approval is
   recorded: the upstream planning steps plus the plan template's
   "Technical design (Stage B)" section (technology, per-component
   implementation strategy, data, API and integration, infrastructure, secrets,
   observability, security, migration). Technical decisions respect the
   architecture; they never redefine responsibilities, add dependencies or
   bypass contracts, and G10 is re-evaluated at the end.

How this is enforced, from advisory to deterministic (instructions alone cannot
force a model, so the later layers refuse to let an unreviewed design through):

| Layer | Effect |
| --- | --- |
| Plan command and plan template (`wrap`) | Stage A, the gate and Stage B in strict order, with "never skip" rules; a notice at the top of `plan.md` |
| `check.py --phase architecture` / `plan` | Stage A record complete and consistent; gate passed; approval recorded; Stage B recorded; G10 passed |
| `/speckit-tasks`, `/speckit-implement` | Stop unless `--phase plan` / `--phase tasks` pass; tasks must trace to components, contracts and requirements |
| Workflow | `design`, check, human `review-architecture` gate, `plan`, check, human review, tasks, check, implement, final check |
| CI | The checker runs for each selected feature |

## Architecture artifacts

Reuse and extend the existing structure; canonical architecture lives in
`architecture/` and feature documents link to it instead of copying it.

```text
architecture/
  registry.json                 index, dependency graph and policy
  invariants.md                 INV-### system invariants
  components/<id>/spec.md       component specification
  components/<id>/contract.md   contract entries
specs/<feature>/
  spec.md                       WHAT: FR-###, numbered acceptance scenarios, SC-###
  architecture.md               Stage A record and gate
  plan.md                       Stage B in "Technical design (Stage B)"
  tasks.md                      tasks with Trace lines
  impact.json                   changed components
```

The formats are the templates in
[`extension/templates`](extension/templates), installed under
`.specify/extensions/cc-architecture/templates/`; the checker validates exactly
those structures and rejects unresolved `TODO(...)` markers. A project
constitution describes principles and project constraints,
`architecture/invariants.md` records system-specific properties, component specs
describe responsibilities, and contracts describe external promises.

### Registry

Each component's spec and contract is the canonical source for that component;
the registry is the index and dependency-policy source.

```json
{
  "version": 1,
  "invariants": "architecture/invariants.md",
  "components": [
    {
      "id": "cart",
      "path": "src/cart",
      "spec": "architecture/components/cart/spec.md",
      "contract": "architecture/components/cart/contract.md",
      "dependencies": ["pricing"]
    },
    {
      "id": "pricing",
      "path": "src/pricing",
      "status": "planned",
      "spec": "architecture/components/pricing/spec.md",
      "contract": "architecture/components/pricing/contract.md",
      "dependencies": []
    }
  ],
  "dependency_policy": {
    "allowed": { "cart": ["pricing"], "pricing": [] },
    "forbidden": { "pricing": ["cart"] }
  }
}
```

Component IDs are lowercase, letter-leading, hyphenated identifiers.
`dependencies` is the declared direct graph; `allowed` is the permitted direct
edge set, keyed by every registered component; the optional `forbidden` map
records prohibited edges that must never be allowed or declared. `status` is
`planned` for a component that is designed but not yet implemented (its
directory may be missing until the verify phase) and `active`, the default, once
implemented; the sample above shows `pricing` while its feature is in progress,
and `examples/cart` shows it implemented. Paths are project-relative and must remain inside the project,
including after resolving symlinks. Active component directories and nonempty
spec, contract and invariants files must exist.

### Component specifications, contracts and invariants

- `components/<id>/spec.md`: an ID line (``- **ID**: `<id>` ``), then Purpose,
  Responsibilities, Scope (Owns, Does not own), Domain concepts, Requirements,
  Dependencies (Component dependencies, External dependencies) and Testability
  (Component tests, Contract tests, Test boundaries, Isolation and test doubles,
  Integration tests). Every declared dependency must cite a contract entry of
  its target, so components depend on contracts, not internals.
- `components/<id>/contract.md`: a component line (``- **Component**: `<id>` ``),
  then one `## <entry-id>: <title>` section per entry with the fields Inputs,
  Outputs, Preconditions, Postconditions, Errors and failure behavior, Data
  ownership, Interaction, Consistency and atomicity, Concurrency (`N/A —
  <reason>` where a field does not apply). A contract's ID is
  `<component-id>.<entry-id>`.
- `invariants.md`: `- **INV-001**: <statement>` with `Derived from` and
  `Verified by` sub-bullets.

Existing free-form specs and contracts migrate when a feature first changes the
component: the check validates these formats only for components the feature
changes, and it requires contract entries (`## <entry-id>: <title>`) wherever a
contract is referenced.

### Feature architecture record

`specs/<feature>/architecture.md` is produced by Stage A and has the sections
Requirement allocation, Component discovery, Component decomposition, Contract
changes, Dependency analysis, Invariants, Test strategy, Architecture Review
Gate (with Principle review) and Amendments. The allocation table maps every
functional requirement (`FR-###`) and acceptance scenario (`US#-AS#`) to its
components, contracts and planned tests, with a `Rev` that fingerprints the
requirement text: if the spec later changes, the check names the changed items
and demands an impact analysis. The gate records the result, open issues and the
approval as `pending`, `approved by <name> on <date>` or
`not required (<reason>)`; the check rejects `not required` whenever a
component, contract or dependency changes.

### Task trace lines

Tasks keep the upstream format and add one indented line per task:

```text
- [ ] T012 [US1] Implement cart.total in src/cart/__init__.py
  - Trace: component=cart; contract=cart.total; covers=FR-001, US1-AS1
```

`test=component|contract|integration` marks test tasks. The check requires a
trace on every user story task and on any task touching a component's path;
that components and contracts exist and the covered requirement is allocated to
a named component; that a task spanning components names the contracts they use;
and that every requirement, every changed component, every new or changed
contract and every added dependency has its tasks and tests.

### Impact file

Each feature has one impact file, e.g. `specs/002-cart-discount/impact.json`:

```json
{
  "version": 1,
  "feature": "002-cart-discount",
  "summary": "Apply percentage discount codes to the cart total.",
  "components": [
    { "id": "cart", "change": "Add total_with_discount.", "evidence": ["src/cart/__init__.py"] },
    { "id": "pricing", "change": "Introduce the discount contract.", "evidence": ["src/pricing/__init__.py"] }
  ],
  "unknowns": []
}
```

List all known changed registered components, including those Stage A introduces,
with nonempty change descriptions. Evidence may stay empty until implementation;
the verify phase requires existing, nonempty evidence files, no unresolved
`unknowns`, and every listed component to be `active`. An empty impact list, a
missing field, unknown IDs, disallowed declared edges, cycles or missing
architecture files fail the checker. A feature with no component impact cannot
pass without an explicit modeled component; the tool does not infer an exemption.
The evidence files' contents and completeness are not validated. Unknowns must
remain recorded until resolved rather than being deleted merely to obtain a pass.

## Deliver a feature

In Copilot chat, create or update the constitution as described above, then:

1. `/speckit-specify` for the feature (WHAT only: stable `FR-###`, numbered
   acceptance scenarios and `SC-###`; no component design) and
   `/speckit-cc-architecture-impact` for the preliminary impact file.
2. Review scope and consequential decisions, then `/speckit-plan`. It performs
   Stage A and the gate, asks you to approve the architecture when approval is
   required, and only then performs Stage B. Stop and review at the gate; the
   agent never approves on your behalf.
3. `/speckit-tasks` (component-oriented, traceable tasks), optionally
   `/speckit-checklist` (adds `checklists/architecture.md`, derived from the
   architecture record), and `/speckit-implement`, which reads each task's
   component spec and contract, changes only the traced components, runs
   component, contract and integration tests, and stops to report any
   architectural deviation.
4. Run project tests and `/speckit-cc-architecture-verify`. Review contract
   behavior, actual dependencies, system invariants and approvals separately:

```sh
python3 .specify/extensions/cc-architecture/scripts/check.py \
  --root . --impact specs/002-cart-discount/impact.json
```

Alternatively, with a CLI-capable supported agent, run
`specify workflow run component-feature -i spec="..." -i impact=specs/002-cart-discount/impact.json`.
The workflow pauses at the specification, architecture, plan and release gates;
a deterministic check runs before the architecture, plan and release reviews. Resume via
`specify workflow resume <run_id>` and, if necessary, `-i spec_verdict=approve`,
`-i architecture_verdict=approve`, `-i plan_verdict=approve`, or
`-i release_verdict=approve` for the corresponding gate. A workflow run can
modify project files and invoke an agent; inspect it first. It does not run
project-specific test commands automatically. The included shell steps use
`python3` and POSIX shell syntax.

## Planning a change after delivery

With the extension and preset installed, invoke the Copilot skill with a feature
path and the desired outcome, for example:

```text
/speckit-change specs/002-cart-discount/ Cap the discount at 20% and specify rounding.
```

The skill compares the request with the current spec and implementation. A bug
fix keeps the requirement intact and adds regression work. An enhancement revises
the existing artifacts. An independent feature gets its own directory. All routes
stay on the current branch and stop before coding. Resume with the same request
after resolving a question or recording the required architecture approval.
Review the reported task delta, then run `/speckit-analyze`, `/speckit-implement`
and `/speckit-converge` against the reported feature.

## Changing approved architecture

A new requirement may introduce a component, a changed requirement may alter a
contract, a component may need to be split or merged, or a dependency redirected.
Do the **impact analysis before editing approved architecture** (`/speckit-plan`
and `/speckit-cc-architecture-design` define the procedure,
`/speckit-cc-architecture-impact` supports it):

1. Find the affected components, contracts and their consumers, dependencies,
   invariants, planned tests, tasks and implemented evidence. When a requirement
   changed, `check.py` reports exactly which allocation rows are stale and the
   components, contracts and tasks they touch; `--requirements` prints the
   current revisions.
2. Classify the change (none, internal, contract, boundary or dependency) and
   change only what is affected. A minor requirement change never calls for a
   full redesign.
3. Record an Amendments row, update the affected allocation `Rev`s and canonical
   artifacts, re-evaluate the affected gate rows, regenerate only the affected
   tasks, and obtain human approval when a component, contract or dependency
   changed. A pending amendment blocks the plan phase and later phases.

## The architecture check

`extension/scripts/check.py` is installed at
`.specify/extensions/cc-architecture/scripts/check.py`:

```sh
python3 .specify/extensions/cc-architecture/scripts/check.py --root . \
  --impact specs/002-cart-discount/impact.json [--phase architecture|plan|tasks|verify]
```

| Phase | Use it | Additionally verifies |
| --- | --- | --- |
| `architecture` | after Stage A | registry, impact, component docs, `architecture.md`, gate, requirement drift; approval may be pending |
| `plan` | after Stage B | approval recorded, G10 passed, `plan.md` Stage B complete for every changed component |
| `tasks` | after `/speckit-tasks` | trace lines, task scope, coverage of requirements, components, contracts and dependencies |
| `verify` (default) | at the end | implementation evidence, no unknowns, changed components `active` |

`--graph` prints the dependency graph as Mermaid, `--requirements` prints each
requirement's revision for the allocation table, and `--principles <dir>` points
at the universal principles (default
`.specify/presets/component-centric/principles`; without them the principle
review is reported as unverified). `extension/scripts/checklist.py` prints the
architecture checklist items and refuses to do so unless the architecture check
passes. The checker rejects a feature without an architecture record, so features
created before 0.3 must be given one before they can pass.

## Adopt incrementally

For an existing system, inventory one owned area first
(`/speckit-cc-architecture-discover`). Record unmodeled areas and uncertainties
in feature documents and the impact file; do not claim the registry covers the
whole system. The check is intentionally scoped to the declared registry and one
explicitly named feature, not a discovery mechanism. Expand coverage only after
owners review the boundaries. See [`examples/cart`](examples/cart): feature
`002-cart-discount` is a complete slice (a new `pricing` component, a dependency,
contracts, invariants, an architecture record, plan, traceable tasks and tests,
checked in CI). Its approval line is an illustrative stamp; `001-cart-total` keeps
the 0.2 layout on purpose and is rejected by the check until it is migrated.

## CI

Commit the installed extension and architecture artifacts according to your
project's Spec Kit policy. In your own CI, install Python and run the checker
for **each explicitly selected feature impact file**, plus your actual tests.
The example in this repository is checked by `.github/workflows/ci.yml`
(`check.py ... --principles principles` for `002-cart-discount`); adapt it for
your own feature selection and do not treat it as complete coverage of unlisted
features. Protect branches and require the job through GitHub settings if
enforcement is desired.

## Local verification

```sh
python3 -m unittest discover -s tests -p 'test_check.py' -v
python3 -m unittest discover -s tests -p 'test_architecture_workflow.py' -v
python3 -m unittest discover -s tests -p 'test_checker_hardening.py' -v
python3 -m unittest discover -s tests -p 'test_package.py' -v
python3 -m unittest discover -s examples/cart/tests -v
python3 extension/scripts/check.py --root examples/cart --impact specs/002-cart-discount/impact.json --principles principles
python3 tests/test_install.py  # requires specify 1.4.8 on PATH
```

- `test_check.py`: registry, impact and path diagnostics.
- `test_architecture_workflow.py`: scenarios for a new project through every
  phase, a plan that skips Architecture Design, the gate and approval rules,
  requirement-change impact analysis and amendments, dependency violations,
  task traceability and the command line.
- `test_checker_hardening.py`: regressions for loopholes found in review: wrapped
  requirement lines, edges and contract entries of new components, planned
  components, bare `none`/`n/a` as evidence, comments in `tasks.md`, and
  malformed input.
- `test_package.py`: manifests, `wrap` placeholders, no new architecture
  command, command wording for the mandatory stages, Spec Kit's path rewriting,
  command tokens, template and checker consistency, the derived checklist,
  workflow structure and that the universal principles are not duplicated.
- `test_install.py` initializes a temporary project, checks development and ZIP
  installs, rendered Copilot skills and the workflow gates with a stub agent. It
  does not invoke a real AI agent or verify an AI-generated constitution.

Relevant upstream references: [preset authoring](https://github.com/github/spec-kit/blob/v1.4.8/docs/presets/developing.md),
[extensions](https://github.com/github/spec-kit/blob/v1.4.8/docs/extensions/developing.md),
and [workflows](https://github.com/github/spec-kit/blob/v1.4.8/docs/workflows/developing.md).

## Upgrading from 0.3.0

Install the 0.4.0 preset to add `/speckit-change` for incremental planning.
Existing feature directories and component registries need no migration.

## Upgrading from 0.2.0

- The preset now wraps `speckit.plan`, `speckit.tasks`, `speckit.implement` and
  `speckit.checklist` and extends the plan template with Stage B; reinstall the
  extension, the preset and the workflow together.
- The checker is stricter on purpose. A feature needs `architecture.md`, a
  Stage B section in `plan.md`, requirement IDs in `spec.md` and traced tasks;
  specs and contracts of changed components use the new formats, and
  `invariants.md` needs `INV-###` entries. Existing registries stay valid.
- The workflow gains `design`, `check-architecture`, `review-architecture`,
  `check-plan` and `check-tasks` steps and an `architecture_verdict` input.

## Design decisions and known limits

- Architecture Design lives in `/speckit-plan` rather than in a new command;
  `/speckit-cc-architecture-design` is the existing extension command that
  defines it.
- Canonical architecture stays project level in `architecture/`; the feature
  record holds only feature-level decisions and a requirement trace.
- Approval is an attestation the checker cannot authenticate; review it in the
  pull request. Preset `wrap` composition and the `{CORE_TEMPLATE}` placeholder
  rely on Spec Kit 1.4.8 behavior. Mandatory extension hooks are deliberately
  not used because they would execute commands automatically.
- Not verified: agent behavior on real features, other Spec Kit versions, and
  the install smoke test against the CLI for these changes.

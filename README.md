# Component-Centric Spec Kit

A reusable, non-fork integration for [GitHub Spec Kit](https://github.com/github/spec-kit).
A **feature** is a delivery unit; a **component** is a persistent architectural
unit. Component design is a **mandatory part of `/speckit-plan`**: the plan runs
Architecture Design and an Architecture Review Gate before any technical design.
The preset extends Spec Kit's specify, plan, tasks, implement and checklist
commands; the extension adds the design, discovery, impact and verification
skills, the artifact templates and a deterministic checker; the workflow
connects them with human review gates.

For incremental work, start with `/speckit-change` for a requested outcome or
[`/speckit-reconcile`](#reconciling-existing-implementation) for code already changed.

## Status and boundaries

Early prototype, tested locally with Specify CLI **1.4.8**, Python 3.11 and
Codex and Copilot skill layouts. This package is not published to a Spec Kit
catalog. The cart example is hand-built. Its approval is illustrative. Tests
use a stub agent and do not establish end-to-end AI behavior.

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

### Recommended installation

[v0.6.0 release](https://github.com/jiaju-yang/cc-spec-kit/releases/tag/v0.6.0)
includes a single executable ZIP containing the architecture extension, the
component-centric preset and the component-feature workflow. It also installs
`/speckit-change`, `/speckit-reconcile` and `/speckit-upgrade`.

Run the following in the **target project directory** on macOS or Linux.
The installer uses the current directory and leaves the ZIP outside the project.
The checksum check must pass before Python runs the installer.

```sh
(
  set -eu
  BASE=https://github.com/jiaju-yang/cc-spec-kit/releases/download/v0.6.0
  ZIP=cc-spec-kit-0.6.0.zip
  DEST=$(mktemp -d)
  curl -fsSL "$BASE/$ZIP" -o "$DEST/$ZIP"
  curl -fsSL "$BASE/SHA256SUMS" -o "$DEST/SHA256SUMS"
  (cd "$DEST" && grep '  cc-spec-kit-0[.]6[.]0[.]zip$' SHA256SUMS | shasum -a 256 -c -)
  python3 "$DEST/$ZIP" --integration codex
  specify bundle list
)
```

Look for `cc-spec-kit v0.6.0` with three components. Run
`specify workflow info component-feature` to inspect the review gates.

To build from source, run `python3 scripts/package_bundle.py` in this repository.
Then change to the target project and run
`python3 /path/to/cc-spec-kit/dist/cc-spec-kit-0.6.0.zip --integration codex`.

Use `--integration copilot` for Copilot. Omitting the flag keeps the project's
active integration or defaults to Codex for new projects. Install the agent
separately. For nonempty, uninitialized directories review the CLI merge prompt.
The installer never forces initialization. Back up customized skills before
installing. The installer refuses a differing package and can resume after
partial installation. It does not roll back earlier steps automatically.

Specify 1.4.8 resolves bundle dependencies through built-ins, installed packages
or catalogs. A bare `specify bundle install` cannot fetch these unpublished
components from the ZIP. Its Python entry point installs the embedded packages
locally, then registers the manifest offline. The final message “0 added, 3
already present” is expected. Specify records these as required dependencies,
so removing the bundle leaves all three installed. For a release, verify the
ZIP against SHA256SUMS before running it.

### Individual packages

For separate installs, initialize Spec Kit first. Use all packages from
the same release. The workflow is
optional for manual delivery. Install the extension before the preset.

```sh
BASE=https://github.com/jiaju-yang/cc-spec-kit/releases/download/v0.6.0
specify extension add cc-architecture --from "$BASE/extension.zip"
specify preset add --from "$BASE/preset.zip"
specify workflow add component-feature --from "$BASE/workflow.zip"
```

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

**From v0.5.0:** use `/speckit-upgrade --check` and review the proposed
v0.6.0 package replacements before `/speckit-upgrade --apply`. No feature or
registry migration is needed. After upgrading, check
`speckit-reconcile/SKILL.md` under `.github/skills/` (Copilot) or `.agents/skills/`
(Codex), and both `reconcile*.py` helpers in `.specify/presets/component-centric/scripts/`.
The bundle installer checks the generated skill for those integrations; it will
not overwrite differing packages. No new dependencies or separate extension command.

The ZIP installer stops when it finds a different package version. For a v0.4.0
project, back up the installed packages and generated skills, review local edits,
then install the new preset to make `/speckit-upgrade` available. Preserve the
existing `--priority` if customized.

```sh
specify preset update component-centric --from https://github.com/jiaju-yang/cc-spec-kit/releases/download/v0.6.0/preset.zip
```

Run the checks below in your coding agent. Align the extension and workflow
to the same release before registering the bundle. Catalog updates require an
install-allowed catalog. A local ZIP install does not configure one.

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

## Reconciling existing implementation

Implementation changes are evidence of change, not automatic approval of requirements.
Use this standalone skill in the consumer Git repository, not as a step of
`component-feature` (which proceeds to implementation). Examples:

```text
/speckit-reconcile 554dc7d
/speckit-reconcile 554dc7d 3e2bc6e
/speckit-reconcile abc123..def456
/speckit-reconcile --working-tree
/speckit-reconcile --base main
/speckit-reconcile --dry-run 554dc7d 3e2bc6e
These changes introduce local deployment support and improve disabled dashboard controls.
```

Use one selector. Commit lists select just those first-parent deltas, not the
commits between them. `A..B` selects B's history excluding A's history. `--base`
compares HEAD with the unique merge base of a local or remote-tracking branch.
Use hashes or simple refs, not revision expressions. Historical analysis needs
complete history. Without a selector, inspect staged, unstaged and relevant
nonignored untracked paths; a clean tree requires explicit scope. Invalid or
mixed selectors stop, never fall back. Put optional context on subsequent lines
or after ` -- ` on a single line. Prefix any selector with `--dry-run` for a
report only. In Codex use the corresponding skill picker or `$speckit-reconcile`.

The metadata helper reports paths, exact renames and HEAD object comparisons,
not patches. The agent checks safe hunks, edited moves, current behavior,
subsequent reversals, ownership and existing evidence. It follows the same
impact, amendment, approval, checklist and task gates as `/speckit-change`.
Only confirmed deltas can change specs. A deployment refinement may need only
operational docs and verification; a restored bug needs no new requirement.
Incompatible contracts, ownership, governance, security and business decisions
require human review. The ID preview helper reuses `[reconcile:kind.slug]`
markers; matching unmarked history and assessing intent remain agent work.

Review the inventory, classifications, findings, proposed/applied artifacts,
remaining tasks, checks and next step. `/speckit-analyze` is read-only;
`/speckit-implement` executes outstanding tasks only when ready, and
`/speckit-converge` checks final consistency and may append missing work, so it
is not a read-only check or a prerequisite for a no-op.
Reconciliation runs none of the implementation or deployment workflow. It
must not change source, tests, deployment configuration, Git state or live
systems. Only affected planning and evidence artifacts may be edited. These
are agent instructions, not an execution sandbox.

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
python3 -m unittest discover -s tests -p 'test_reconcile.py' -v
python3 -m unittest discover -s examples/cart/tests -v
python3 extension/scripts/check.py --root examples/cart --impact specs/002-cart-discount/impact.json --principles principles
python3 tests/test_install.py  # requires specify 1.4.8 on PATH
python3 tests/test_bundle.py   # builds and installs a temporary ZIP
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
- `test_reconcile.py` exercises real temporary Git histories, read-only helpers,
  ID reuse, gates and cart regressions. The agent must still interpret evidence
  and author edits. See [semantic acceptance cases](tests/reconcile-scenarios.md).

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
- Not verified: agent behavior on real features, other Spec Kit versions and remote release publication.

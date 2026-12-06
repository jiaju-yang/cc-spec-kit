# Component-Centric Spec Kit

A reusable, non-fork integration for [GitHub Spec Kit](https://github.com/github/spec-kit).
A **feature** is a delivery unit; a **component** is a persistent architectural
unit. The preset extends Spec Kit's existing specify, plan and tasks artifacts;
the extension adds discovery, design, impact and verification skills; the
workflow connects them with human review gates.

## Status and boundaries

Early prototype, tested locally with Specify CLI **1.4.8**, Python 3.11 and
Copilot's skills layout on macOS. The example is a hand-built, working feature
slice, not evidence that an agent ran the full workflow. The package is not
published to a Spec Kit catalog.
Other Spec Kit versions, operating systems, agents and automated AI workflow
dispatch have not been verified. CI configuration is provided but has not
necessarily run on GitHub. Preset composition and rendered command skills were
checked, but generation of a real feature from the composed template was not:
the upstream feature generator uses shell indirect expansion, which this
environment does not execute.

Instructions and human reviews are **advisory**, not executable guarantees.
The checker verifies only the declared metadata described below. It does not
inspect imports, establish complete impact coverage, execute tests, validate
contract semantics or establish approval. Its success explicitly reports these
as unverified. A human owns significant business or architecture decisions and
high-risk approvals; the AI supplies implementation and evidence.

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
specify extension add cc-architecture --from https://github.com/jiaju-yang/cc-spec-kit/releases/download/v0.2.0/extension.zip
specify preset add --from https://github.com/jiaju-yang/cc-spec-kit/releases/download/v0.2.0/preset.zip
specify workflow add component-feature --from https://github.com/jiaju-yang/cc-spec-kit/releases/download/v0.2.0/workflow.zip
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

## Adopt incrementally

Create `architecture/registry.json` using the example below as a schema guide,
and create the referenced project files. Each component's spec and contract is
the canonical source for that component; the registry is the index and
dependency-policy source, while `architecture/invariants.md` holds system-wide
invariants. Feature documents link to these instead of copying them. See
[`examples/cart`](examples/cart) for a complete working vertical slice.

For an existing system, inventory one owned area first. Record unmodeled areas
and uncertainties in feature documents and the impact file; do not claim the
registry covers the whole system. The check is intentionally scoped to the
declared registry and one explicitly named feature, not a discovery mechanism.
Expand coverage only after owners review the boundaries.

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
      "dependencies": []
    }
  ],
  "dependency_policy": { "allowed": { "cart": [] } }
}
```

Component IDs are lowercase, letter-leading, hyphenated identifiers.
`dependencies` is the declared direct graph; `allowed` is the permitted direct
edge set, keyed by every registered component. Paths are project-relative and
must remain inside the project, including after resolving symlinks. Component
directories and nonempty spec, contract and invariants files must exist.

Each feature has one impact file, e.g. `specs/001-cart-total/impact.json`:

```json
{
  "version": 1,
  "feature": "001-cart-total",
  "summary": "Introduce cart totals.",
  "components": [
    { "id": "cart", "change": "Implement totals.", "evidence": ["tests/test_cart.py"] }
  ],
  "unknowns": []
}
```

List all known affected registered components with nonempty change descriptions
and existing, nonempty evidence files. An empty impact list, a missing field,
unresolved `unknowns`, missing evidence, unknown IDs, disallowed declared
edges, cycles or missing architecture files fail the checker. A feature with no
component impact cannot pass without an explicit modeled component; the tool
does not infer an exemption. The evidence files' contents and completeness are
not validated. Unknowns must remain recorded until resolved rather than being
deleted merely to obtain a pass.

## Deliver a feature

In Copilot chat, create or update the constitution as described above, then:

1. `/speckit-specify` for the feature and `/speckit-cc-architecture-impact`
   to create its impact file. Use `/speckit-cc-architecture-discover` and
   `/speckit-cc-architecture-design` as needed.
2. Review scope and consequential decisions, then `/speckit-plan`,
   `/speckit-tasks`, and `/speckit-implement`.
3. Run project tests and `/speckit-cc-architecture-verify`. Review contract
   behavior, actual dependencies, system invariants and approvals separately:

```sh
python3 .specify/extensions/cc-architecture/scripts/check.py \
  --root . --impact specs/001-cart-total/impact.json
```

Alternatively, with a CLI-capable supported agent, run
`specify workflow run component-feature -i spec="..." -i impact=specs/001-cart-total/impact.json`.
The workflow pauses at specification, plan and release gates; review before
approving. Resume via `specify workflow resume <run_id>` and, if necessary,
`-i spec_verdict=approve`, `-i plan_verdict=approve`, or
`-i release_verdict=approve` for the corresponding gate. A workflow run can
modify project files and invoke an agent; inspect it first. It does not run
project-specific test commands automatically. The included shell step uses
`python3` and POSIX shell syntax.

## CI

Commit the installed extension and architecture artifacts according to your
project's Spec Kit policy. In your own CI, install Python and run the checker
for **each explicitly selected feature impact file**, plus your actual tests.
The example in this repository is checked by `.github/workflows/ci.yml`; adapt
it for your own feature selection and do not treat it as complete coverage of
unlisted features. Protect branches and require the job through GitHub settings
if enforcement is desired.

## Local verification

```sh
python3 -m unittest discover -s tests -p 'test_check.py' -v
python3 -m unittest discover -s examples/cart/tests -v
python3 extension/scripts/check.py --root examples/cart --impact specs/001-cart-total/impact.json
python3 tests/test_install.py  # requires specify 1.4.8 on PATH
```

The install smoke test initializes a temporary project, checks development and
ZIP installs and rendered Copilot skills, and exercises workflow gates and the
checker with a stub agent. It does not invoke a real AI agent or verify an
AI-generated constitution. Relevant
upstream references: [preset authoring](https://github.com/github/spec-kit/blob/v1.4.8/docs/presets/developing.md),
[extensions](https://github.com/github/spec-kit/blob/v1.4.8/docs/extensions/developing.md),
and [workflows](https://github.com/github/spec-kit/blob/v1.4.8/docs/workflows/developing.md).

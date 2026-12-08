## Component-centric implementation workflow (mandatory)

Before the upstream Outline:

1. Locate the feature's `impact.json` and run
   `python3 .specify/extensions/cc-architecture/scripts/check.py --root . --impact <feature-dir>/impact.json --phase tasks`
   (project-relative path). If it fails, STOP and report the diagnostics: do not implement against architecture that
   is missing, unapproved or inconsistent, or against tasks that are not traceable. Point the user to
   `__SPECKIT_COMMAND_CC-ARCHITECTURE_DESIGN__` for architecture diagnostics and `__SPECKIT_COMMAND_TASKS__` for task
   diagnostics.
2. Treat `checklists/architecture.md`, when it exists, like every other checklist in the upstream status table:
   unchecked items are a FAIL that needs the user's explicit decision.

For every task you implement:

- Read the Component Specification and the contract of each component in the task's Trace line, and the invariants
  it touches, before changing code.
- Follow the contract: inputs, outputs, preconditions, postconditions, error and failure behavior, consistency and
  concurrency promises. Never change a contract implicitly.
- Change only the files of the traced component(s) and their tests. Do not modify an unrelated component; a change
  needed elsewhere is an architectural deviation (below).
- Implement and run the component's tests, then run the contract tests of every contract the task touches and the
  integration tests of every dependency it uses. Report the actual commands and results; never claim a test passed
  without running it.

{CORE_TEMPLATE}

## Component-centric guidance

### Architectural deviations

Stop and report immediately, instead of working around it, when implementation would change another component, a
public contract, the dependency graph or an invariant; needs a dependency that the policy does not allow or
forbids; or contradicts the plan or the architecture. Do not silently adapt the design. Wait for human direction,
then follow "Changing approved architecture" in `__SPECKIT_COMMAND_CC-ARCHITECTURE_DESIGN__` before continuing, and
update the affected tasks.

### Keeping architecture artifacts true

When an approved design change occurs, update the canonical artifacts (registry, component specs, contracts,
invariants) and the feature's `architecture.md` (Amendments) in the same change. When a planned component is
implemented, set its registry `status` to `active` and record its files and tests as evidence in `impact.json`.

### Completion

Before reporting completion run the check without a phase (`verify`) and the project's own tests, and report any
failing or unverifiable item instead of claiming success. List the architectural deviations reported and the
architecture artifacts changed.

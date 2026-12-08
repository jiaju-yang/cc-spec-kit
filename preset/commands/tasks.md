## Component-centric tasks workflow (mandatory)

Before the upstream Outline:

1. Locate the feature's `impact.json` and run
   `python3 .specify/extensions/cc-architecture/scripts/check.py --root . --impact <feature-dir>/impact.json --phase plan`
   (project-relative path). If it fails or `architecture.md` is missing, STOP: report the diagnostics and point the
   user to `__SPECKIT_COMMAND_PLAN__` and `__SPECKIT_COMMAND_CC-ARCHITECTURE_DESIGN__` (Architecture Design and its
   gate, then technical design). Do not generate tasks from architecture that is missing, unapproved or
   inconsistent.
2. In addition to the upstream design documents, read the feature's `architecture.md` (requirement allocation,
   decomposition, contract and dependency changes, test strategy) and the registry, specs, contracts and invariants
   of the changed components.

The component-oriented rules at the end extend the upstream task format and apply to every task.

{CORE_TEMPLATE}

## Component-centric guidance

### Component-oriented tasks

- Keep the upstream organization by user story. Within each story group tasks by component, ordered by the
  dependency graph (a component after the components it depends on) and contract before implementation.
- One task, one scope: a task changes one component. A task that must change several components names every one of
  them and the contracts through which they interact; use it only when the work cannot be split without breaking a
  contract.
- Never modify a component that the task does not name. If the work needs a change to another component, a contract
  or the dependency graph, that is an architecture change, not a task: use "Changing approved architecture" in
  `__SPECKIT_COMMAND_CC-ARCHITECTURE_DESIGN__`.

### Trace lines

Every task of a user story phase, and every task whose files fall inside a registered component's path, has an
indented Trace line directly below it. The first line keeps the upstream format exactly.

```text
- [ ] T012 [US1] Implement cart.total in src/cart/__init__.py
  - Trace: component=cart; contract=cart.total; covers=FR-001, US1-AS1
```

- `component`: registered component ID(s) the task changes.
- `contract`: contract ID(s) as `<component-id>.<entry-id>` that the task implements, tests or relies on, or
  `internal` when no contract is touched. Several components require the contracts through which they interact.
- `covers`: requirement, acceptance scenario or success criterion IDs from the feature spec. Each must be allocated to
  one of the task's components in the requirement allocation of `architecture.md`.
- `test`: `component`, `contract` or `integration`, only on tasks that write tests of that level.

### Required tasks

- Every requirement and acceptance scenario in the allocation is covered by at least one task.
- Every changed component has a component test task (`test=component`), every new or changed contract has a contract
  test task (`test=contract`), and every added dependency has an integration test task (`test=integration`) naming
  both components. Prefer test tasks before the implementation they verify.
- Tasks to update the canonical artifacts (registry status, specs, contracts, invariants), to record impact evidence
  in `impact.json` and to run the architecture check, as in the template's component verification section.
- Mark consequential decisions that need human review.

### After generation

Run the check with `--phase tasks`, fix every diagnostic, and add the check result to the completion report.

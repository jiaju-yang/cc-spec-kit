---
description: Analyze and record feature component impact, including the impact of requirement changes
---

# Analyze feature impact

Input: $ARGUMENTS

Read the feature spec, the registry, the relevant component specs, contracts and code, and, when it exists, the
feature's `architecture.md`. The feature's `impact.json` has `version: 1`, a non-empty `feature` identifier and
`summary`, `components` containing objects with `id`, `change` and an `evidence` array of project-relative file
paths, and an `unknowns` array. Distinguish observed facts from assumptions, and never claim an incomplete inventory
is complete. Use this command in one of three situations.

## Preliminary impact (before the plan)

List the registered components the feature is known to touch and record unresolved questions in `unknowns`. Do not
decide new components here: component design is Stage A of `__SPECKIT_COMMAND_PLAN__`
(`__SPECKIT_COMMAND_CC-ARCHITECTURE_DESIGN__`). Identify compatibility, system invariants and required human
approvals in the feature documents.

## Refresh after Stage A

List every changed component in the feature's `architecture.md` decomposition (new components are listed with the
registry status `planned`), resolve the unknowns that Stage A answered and keep those it did not. Evidence may stay
empty until implementation; list the implementing files and tests once they exist.

## Impact of a requirement change

Run `python3 .specify/extensions/cc-architecture/scripts/check.py --root . --impact <feature-dir>/impact.json --phase architecture`.
When requirements changed since the architecture was allocated, it names the changed items, the affected components
and contracts, and the tasks that cover them. Do the impact analysis **before** editing approved architecture:

1. Use the requirement allocation to find the affected components, contracts and their consumers (through the
   registry dependencies), dependencies, invariants, planned tests, tasks and implemented evidence. Print the current
   revisions with the check's `--requirements` option.
2. Classify the change: no architecture impact, internal change, contract change, or boundary or dependency change
   (a new component, a split, a merge, a redirected dependency). Keep it proportionate: change only what is affected.
3. Record one Amendments row in `architecture.md` and update the Rev of the affected allocation rows; update
   `impact.json`. Follow "Changing approved architecture" in `__SPECKIT_COMMAND_CC-ARCHITECTURE_DESIGN__` for the
   rest, including human approval when a component, contract or dependency changed.

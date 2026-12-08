---
description: Verify architecture and report remaining risks
---

# Verify architecture

Input: $ARGUMENTS

Run `python3 .specify/extensions/cc-architecture/scripts/check.py --root . --impact <feature-dir>/impact.json --phase <phase>`
with the actual project-relative impact path. Choose the phase from the input or from where the feature is:

- `architecture`: after Stage A. The component design, contracts, dependencies, invariants, requirement allocation
  and Architecture Review Gate are complete and consistent; human approval may still be pending.
- `plan`: after technical design. Approval is recorded, gate item G10 passes and the technical design covers every
  changed component.
- `tasks`: after task generation. Every task traces to components, contracts and requirements, and the required
  component, contract and integration test tasks exist.
- `verify` (the default): everything, plus implementation evidence, no unresolved unknowns and every changed
  component `active`.

Report the exit status and every diagnostic, and fix none of them silently. The check verifies declared structure
and consistency only. Review separately, and report anything not reviewed as unverified rather than passed:

- the actual dependencies in the code (imports and calls) against the declared dependency graph and policy;
- the implementation against each contract, and the invariants against their verification;
- that the component, contract and integration tests were actually run, with their results;
- that every recorded approval reflects a real human decision, and that the principle review evidence is sound.

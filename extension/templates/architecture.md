# Architecture Design: TODO(feature title)

<!--
  Stage A of the plan: the component design for this feature, produced and approved BEFORE any technical
  design. Replace every TODO(...) marker; the architecture check rejects leftovers.

  Canonical architecture lives under architecture/ (registry.json, components/<id>/spec.md and contract.md,
  invariants.md). This record links to it and captures the feature-level decisions. Do not copy specs or
  contracts into it. Keep a section short when little changes, but never delete one: write "None — <reason>"
  where nothing applies.

  A component is an architectural unit with a responsibility and a contract. It is not a package, class,
  service or deployment unit, and one component may contain many modules. Do not choose technologies here.
-->

- **Feature**: `TODO(feature-id)`
- **Spec**: [spec.md](spec.md)
- **Impact**: [impact.json](impact.json)

## Requirement allocation

<!--
  One row per functional requirement (FR-###) and acceptance scenario (US#-AS#) in spec.md; success criteria
  (SC-###) may be added. Each row names the owning component(s) and the contract entries involved
  (<component-id>.<entry-id>), or `none` with a reason in Notes.

  Rev is the requirement's current revision. Run
  python3 .specify/extensions/cc-architecture/scripts/check.py --root . --impact <impact.json> --requirements
  and copy it. When the spec later changes, the revision no longer matches and the check demands an impact
  analysis before the architecture can be relied on again.
-->

| Item | Rev | Components | Contracts | Planned tests | Notes |
|------|-----|------------|-----------|---------------|-------|
| TODO(item) | TODO(rev) | TODO(components) | TODO(contracts) | TODO(planned-tests) | |

## Component discovery

### Responsibilities identified

<!--
  The system responsibilities this feature involves, derived from the functional requirements, user stories and
  acceptance scenarios, domain entities and business rules, external integrations and the existing
  architecture. Group them by cohesion. Do not derive responsibilities or components from packages, database
  tables, API endpoints, infrastructure services or technical layers.
-->

TODO(responsibilities)

### Candidates considered

<!--
  Candidate components, including reuse of existing components and merge or split alternatives, and why each
  was accepted or rejected. A single component is legitimate; justify it here.
-->

TODO(candidates)

### Boundary justification

<!--
  Why these boundaries: cohesion, independent reasons to change, data ownership, testability. Why not fewer or
  more components. Avoid unnecessary fragmentation and premature service boundaries.
-->

TODO(boundary-justification)

## Component decomposition

<!--
  One row per component this feature creates, changes or relies on.
  Change: new | boundary-change (responsibility moved, split or merged) | contract-change | internal (no
  boundary or contract effect) | consumer (relied on, unchanged) | removed.
  Every changed component (all except consumer and removed) must also be listed in impact.json, and its spec
  and contract must follow component-spec.md and component-contract.md.
-->

| Component | Change | Rationale |
|-----------|--------|-----------|
| TODO(component) | TODO(change) | TODO(rationale) |

## Contract changes

<!--
  Contract entries added, changed or removed, as <component-id>.<entry-id>.
  Change: new | changed | removed. Compatibility: whether and how consumers are affected.
  Write "None — <reason>" instead of a table when no contract changes.
-->

| Contract | Change | Compatibility |
|----------|--------|---------------|
| TODO(contract) | TODO(change) | TODO(compatibility) |

## Dependency analysis

### Dependency changes

<!--
  Dependencies added or removed between components, with the contract entries relied on. The registry
  (architecture/registry.json) is the source of truth for the graph; list only the changes here.
  Write "None — <reason>" instead of a table when no dependency changes.
-->

| From | To | Change | Contracts |
|------|----|--------|-----------|
| TODO(from) | TODO(to) | TODO(change) | TODO(contracts) |

### Allowed and forbidden interactions

<!--
  Which interactions the dependency policy allows for the components in scope, and which are forbidden and why.
  Use dependency inversion where business behavior would otherwise depend on infrastructure.
-->

TODO(interactions)

### Cycle analysis

<!-- Potential circular dependencies considered and how they are avoided. -->

TODO(cycles)

### Graph

<!--
  Generate with python3 .specify/extensions/cc-architecture/scripts/check.py --root . --graph
  A solid arrow means that its source depends on its target; a dotted arrow is allowed but not declared.
-->

```mermaid
graph TD
  TODO(graph)
```

## Invariants

<!--
  Architecture invariants this feature must keep true, as IDs from architecture/invariants.md.
  Relation: preserved | introduced | changed. Add introduced invariants to architecture/invariants.md first.
  Write "None — <reason>" instead of a table when no invariant is affected.
-->

| Invariant | Relation | Notes |
|-----------|----------|-------|
| TODO(invariant) | TODO(relation) | |

## Test strategy

### Component and contract tests

<!--
  One row per changed component: how it is tested in isolation and how its contract entries are verified.
  The details live in the component spec's Testability section; summarize and link.
-->

| Component | Plan |
|-----------|------|
| TODO(component) | TODO(plan) |

### Integration tests

<!--
  One row per added dependency, written as `orders -> cart`: the interaction tested across the boundary and which
  side is replaced by a test double. Write "None — <reason>" when no dependency is added.
-->

| Dependency | Plan |
|------------|------|
| TODO(from) -> TODO(to) | TODO(plan) |

## Architecture Review Gate

<!--
  Technical design (Stage B) must not start until this gate has passed and the approval below is recorded.
  Evaluate every row with evidence (a section, a file or a check result).
  Result: pass | fail | n/a (only G5, G6 and G9, with a reason) | pending (only G10, until Stage B ends).
  Never mark a row pass without evidence. Never mark the gate passed while issues are open: list them, resolve
  them and re-run
  python3 .specify/extensions/cc-architecture/scripts/check.py --root . --impact <impact.json> --phase architecture
-->

| ID | Criterion | Result | Evidence |
|----|-----------|--------|----------|
| G1 | All relevant system responsibilities have been considered | TODO(g1-result) | TODO(g1-evidence) |
| G2 | Component boundaries are explicit and justified | TODO(g2-result) | TODO(g2-evidence) |
| G3 | Every component has a defined responsibility | TODO(g3-result) | TODO(g3-evidence) |
| G4 | Component contracts are sufficiently specified | TODO(g4-result) | TODO(g4-evidence) |
| G5 | Dependency directions are documented and valid | TODO(g5-result) | TODO(g5-evidence) |
| G6 | No circular or forbidden dependencies exist | TODO(g6-result) | TODO(g6-evidence) |
| G7 | Universal Architecture Principles are respected | TODO(g7-result) | TODO(g7-evidence) |
| G8 | Independent testability has been addressed | TODO(g8-result) | TODO(g8-evidence) |
| G9 | Data integrity, atomicity, concurrency and failure isolation have been considered where relevant | TODO(g9-result) | TODO(g9-evidence) |
| G10 | Technical design is consistent with the architecture | pending | Evaluated at the end of Stage B |

### Principle review

<!--
  One row per principle in the installed principle files (.specify/presets/component-centric/principles/), using
  each principle's name exactly as written there. Result: pass | n/a | exception. An exception needs a recorded
  human decision in the project constitution and makes human approval mandatory.
-->

| Principle | Result | Evidence |
|-----------|--------|----------|
| TODO(principle) | TODO(result) | TODO(evidence) |

- **Gate result**: TODO(gate-result)
- **Open issues**: TODO(open-issues)
- **Approval**: TODO(approval)

<!--
  Gate result: passed | failed. Open issues: none, or each unresolved issue. Approval: pending, or
  "approved by <name> on YYYY-MM-DD", or "not required (<reason>)".

  Human approval is required when a component is new, split, merged or removed or gets a contract change, when
  a dependency is added or removed, or when a principle exception is recorded; the check rejects "not required"
  in those cases. Record "approved by" only after a human explicitly approved in this session or at a workflow
  gate. Never approve on a human's behalf, and never present incomplete architecture as approved.
-->

## Amendments

<!--
  Changes to this architecture after it was first approved. Do the impact analysis BEFORE editing approved
  architecture: identify the affected components, contracts, dependencies, invariants, tests and tasks, then
  record one row per change and update only what the analysis shows is affected. Replace the line below with
  a table:

  | ID | Date | Trigger | Impact analysis | Components | Contracts | Tasks and tests | Approval |
  |----|------|---------|-----------------|------------|-----------|-----------------|----------|
  | A1 | YYYY-MM-DD | FR-002 changed | ... | cart | cart.total | T010, T012 | pending |
-->

None — no changes since the first approval.

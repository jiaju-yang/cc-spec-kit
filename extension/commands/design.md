---
description: Architecture Design (Stage A of the plan) and approved architecture changes
---

# Architecture Design

Input: $ARGUMENTS

This command is **Stage A of `__SPECKIT_COMMAND_PLAN__`**: component design that is mandatory before any technical
design. The plan command invokes it (or follows it) whenever the architecture is missing or incomplete, and you may
also run it directly, for example to prepare the architecture before planning or to revise a boundary after
approval. It defines Stage A, the Architecture Review Gate and the rules for changing approved architecture.
Technical design (Stage B) is the upstream planning work that follows the gate; its rules live in the plan command.

Rules that cannot be waived:

- Complete Stage A and pass the gate **before** any technical planning. Do not fill the Technical Context, choose
  technologies or run research for the plan until the gate has passed and the approval is recorded.
- If the gate has not passed or the approval is pending, report that clearly and stop; the plan command must not
  continue to technical planning.
- Never record human approval yourself. Write "approved by" only after a human explicitly approved in this session,
  or when the input states that a human approved at a named workflow gate.
- Report incomplete or failing architecture as such. Never present it as approved.

## Artifacts and checks

Canonical architecture lives in `architecture/` (`registry.json`, `components/<id>/spec.md` and `contract.md`,
`invariants.md`). `specs/<feature>/architecture.md` records this feature's decisions and links to it; never copy
canonical specs or contracts into feature documents. The artifact formats are the files in
`.specify/extensions/cc-architecture/templates/` (`architecture.md`, `component-spec.md`, `component-contract.md`,
`invariants.md`). Follow them exactly, replace every `TODO(...)` marker, and write `N/A — <reason>` instead of
deleting a field. The deterministic check is

`python3 .specify/extensions/cc-architecture/scripts/check.py --root . --impact <feature-dir>/impact.json --phase <phase>`

with a project-relative impact path and the phase `architecture` (after Stage A), `plan` (after Stage B), `tasks` or
`verify`. It verifies structure and consistency, not quality; it never replaces your review or a human's.

## Stage A procedure

Read first: the feature spec; `.specify/memory/constitution.md`; the installed principles in
`.specify/presets/component-centric/principles/`; `architecture/registry.json` with the component specs, contracts
and invariants it references; the feature's `impact.json` if it exists; and the relevant existing code and tests.
Treat a missing or template-only constitution, or one that weakens an installed principle, as an open issue for a
human to resolve; never resolve it silently. If `architecture.md` already exists this is a resumption: run the
check; when the architecture is approved and the requirements are unchanged, report that Stage A is complete and
stop; otherwise follow "Changing approved architecture".

If `architecture/registry.json` does not exist, create it with `architecture/invariants.md`. Registry shape:
`{"version": 1, "invariants": "architecture/invariants.md", "components": [{"id": "cart", "path": "src/cart",
"status": "planned", "spec": "architecture/components/cart/spec.md", "contract":
"architecture/components/cart/contract.md", "dependencies": []}], "dependency_policy": {"allowed": {"cart": []},
"forbidden": {}}}`. A component is `planned` until implemented, then `active` (or omit `status`). `allowed` has an
entry for every component. If `impact.json` is missing, create it as described by
`__SPECKIT_COMMAND_CC-ARCHITECTURE_IMPACT__`.

1. **Discover components.**
   - Inventory responsibilities before naming any component: from functional requirements, user stories and
     acceptance scenarios, domain entities and business rules, system responsibilities (what must always hold and
     who decides), external integrations and the existing architecture. Every requirement gets an owner.
   - Group responsibilities into candidate components by cohesion: behavior, rules, data and invariants that change
     together and can be owned by one party behind an explicit boundary.
   - Do not derive components from programming-language packages, database tables, API endpoints, infrastructure
     services or technical layers; those are implementation structure and belong to Stage B.
   - A component is an architectural unit with a responsibility and a contract, not a module, class, service or
     deployment unit, and it may contain many modules. Do not assume microservices. Avoid unnecessary
     fragmentation and premature boundaries; a single component is legitimate when the record justifies it.
   - Prefer existing components. Propose a new one only when no existing component can own the responsibility
     without losing cohesion. Record the alternatives considered (reuse, merge, split) and why they were rejected.
   - For an existing system without a registry, model only the area this feature touches and record unmodeled
     areas and uncertainties; do not claim whole-system coverage.
   - Do not select technologies in this stage.
2. **Decompose.** For each new or changed component write its spec from `component-spec.md` (unique ID, name,
   purpose, responsibilities, scope with what it owns and does not own, domain concepts, related requirements,
   external dependencies, testability), register it in `registry.json`, and list every changed component in
   `impact.json`. Fill "Component decomposition" in `architecture.md`.
3. **Define contracts.** For each contract entry write the contract from `component-contract.md`: inputs, outputs,
   preconditions, postconditions, errors and failure behavior, data ownership, interaction mechanism, consistency
   and atomicity, concurrency. Describe observable behavior only, without implementation details or technology
   names. A contract's project-wide ID is `<component-id>.<entry-id>`. Record additions and changes, with their
   compatibility, under "Contract changes".
4. **Analyze dependencies.** Declare direct dependencies in the registry and permitted edges in
   `dependency_policy.allowed`; record prohibited edges that matter in `forbidden`. A dependency means relying on a
   named contract entry of another component, cited in the consumer's spec under "Component dependencies". Where
   business behavior would depend on infrastructure, invert the dependency: the depending component owns the
   contract it needs and the infrastructure side implements it. Generate the graph with the check's `--graph` option
   and record dependency changes, allowed and forbidden interactions and the cycle analysis under "Dependency
   analysis".
5. **Assess testability.** For every component define in its spec how it is tested independently through
   observable behavior, how each contract entry is verified, the test boundaries, which external dependencies need
   isolation or test doubles, and the integration tests across each dependency. A component that cannot be tested
   without the complete system is not ready; redesign the boundary. Summarize under "Test strategy".
6. **Record invariants.** Add system-specific invariants to `architecture/invariants.md` with unique `INV-###` IDs,
   each derived from a universal principle (cited by name), a contract or a requirement, and each with how it is
   verified. Consider: dependency direction stays consistent, components communicate only through contracts,
   internal details do not leak across boundaries, business behavior does not depend on infrastructure
   implementations, data integrity and atomicity hold, and a failure in one component does not fail unrelated ones.
   Do not restate or redefine the universal principles. List the affected invariants under "Invariants".
7. **Allocate requirements.** Fill "Requirement allocation": every functional requirement and acceptance scenario
   gets its owning component(s) and the contracts and planned tests that satisfy it. Run the check with
   `--requirements` and copy each item's Rev.
8. **Evaluate the gate** and **request approval** as described next.

## Architecture Review Gate

Evaluate every row G1–G10 of the gate table in `architecture.md`, and every principle in the installed principle
files under "Principle review": G1 all relevant system responsibilities considered; G2 boundaries explicit and
justified; G3 every component has a defined responsibility; G4 contracts sufficiently specified; G5 dependency
directions documented and valid; G6 no circular or forbidden dependencies; G7 universal principles respected and
not weakened by the constitution; G8 independent testability addressed; G9 data integrity, atomicity, concurrency
and failure isolation considered where relevant; G10 technical design consistent with the architecture, which stays
`pending` until the end of Stage B.

- Mark a row `pass` only with concrete evidence. Run the check with `--phase architecture` and read its output;
  it verifies structure, so the judgement of quality is yours.
- If a row fails or any issue is open, list the unresolved issues under "Open issues", resolve them (revise the
  design, and ask a human for decisions that are theirs), and re-evaluate. Repeat until the gate passes. Never mark
  the gate passed with open issues, never mark a row `pass` to unblock yourself, and never present incomplete
  architecture as approved. If an issue needs a human decision, record it, set the gate result to `failed` and
  stop.
- Human approval is required when a component is new, split, merged or removed or gets a contract change, when a
  dependency is added or removed, or when a principle exception is recorded. Present a concise summary
  (components, contracts, dependencies, invariants, open decisions) and ask the human to approve; record
  `approved by <name> on <YYYY-MM-DD>` only after an explicit approval. If you cannot ask, leave the approval
  `pending`, report it and stop. If approval is not required, record `not required (<reason>)`.

## Handing over to technical design

Stage A is complete only when `--phase architecture` passes and the approval is recorded as approved or not
required. Report the artifacts created or changed, the result of each gate row, the approval state and the check
output. Technical design (Stage B) then follows under the "Stage B rules" of `__SPECKIT_COMMAND_PLAN__`.

## Changing approved architecture

Triggers: the check reports changed requirements, a Stage B or implementation finding, or a human asks for a new
component, a split or merge, or a redirected dependency.

1. **Impact analysis first.** Do not edit approved architecture before it. Use the allocation table and the check
   output to identify the affected components, contracts (and their consumers through the registry
   dependencies), dependencies, invariants, tests, tasks and implemented evidence. Classify the change: no
   architecture impact, internal change, contract change, or boundary or dependency change.
2. **Stay proportionate.** Change only what the analysis shows is affected; unaffected components, contracts and
   approvals stay as they are. A minor requirement change does not justify redesigning the architecture.
3. **Record it.** Add one Amendments row to `architecture.md` (trigger, impact analysis, affected components,
   contracts, tasks and tests, approval) and update the Rev of the affected allocation rows.
4. **Re-validate.** Update the canonical artifacts of the affected components, re-evaluate the affected gate
   rows, run the check, and obtain human approval when a component, contract or dependency changed.
5. **Propagate.** Update the affected parts of `plan.md`, regenerate only the affected tasks with
   `__SPECKIT_COMMAND_TASKS__`, and update `impact.json`.

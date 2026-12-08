## Component-centric plan workflow (mandatory)

This command runs two mandatory stages in strict order. This section takes precedence over the order of the
upstream instructions below.

1. Complete the upstream Pre-Execution Checks and its setup and context-loading steps.
2. **Stage A — Architecture Design.** Run
   `python3 .specify/extensions/cc-architecture/scripts/check.py --root . --impact <feature-dir>/impact.json --phase architecture`
   (project-relative path). If `architecture.md` is missing or the check fails, perform Stage A with
   `__SPECKIT_COMMAND_CC-ARCHITECTURE_DESIGN__`; if you cannot invoke it, read
   `.specify/extensions/cc-architecture/commands/design.md` and follow its Stage A procedure yourself. Stage A is
   component discovery, decomposition, contracts, dependency analysis, testability and invariants, followed by the
   Architecture Review Gate. Never summarize or shorten it.
3. **Architecture Review Gate.** Stage B MUST NOT start until the check passes and `architecture.md` records the
   approval as approved by a human or as not required. If approval is pending but the user input states that a
   human approved at a named workflow gate, record that approval; never record one on your own.
4. **Stage B — Technical Design.** Only now perform the upstream planning steps (fill the Technical Context,
   evaluate the Constitution Check, run Phase 0 research, produce the Phase 1 design artifacts) and complete the
   plan template's "Technical design (Stage B)" section, under the "Stage B rules" at the end of this command.

Rules that cannot be waived:

- Never skip, merge, reorder or abbreviate the stages. Do not fill the Technical Context, choose technologies or run
  technical research before the gate has passed.
- Never present incomplete or failing architecture as approved. If the gate fails or approval is pending, stop,
  report the unresolved issues or the pending approval, and do not continue to Stage B.
- A change to approved architecture (a new or changed requirement, a new component, a split or merge, a redirected
  dependency) needs impact analysis first, as described in `__SPECKIT_COMMAND_CC-ARCHITECTURE_DESIGN__`.

{CORE_TEMPLATE}

## Component-centric guidance

Canonical architecture lives in `architecture/` (registry, component specs and contracts, invariants);
`specs/<feature>/architecture.md` records this feature's decisions and links to it. Do not copy canonical specs or
contracts into feature documents, and do not duplicate the universal principles: the installed principle files in
`.specify/presets/component-centric/principles/` and the project constitution are authoritative.

### Stage B rules

- Follow the upstream steps and the plan template's "Technical design (Stage B)" section in order: technology
  selection and justification, internal implementation strategy per component, data models and persistence, API and
  integration design, infrastructure and deployment, configuration and secrets, observability, security, migration
  and compatibility.
- Technical decisions respect the approved architecture. Do not redefine component responsibilities, add
  dependencies between components, bypass contracts or move data ownership. The feature's `contracts/` directory
  holds external interface contracts only; component contracts stay in `architecture/`. Entities in
  `data-model.md` belong to the component that the requirement allocation names.
- If a technical finding requires an architecture change, stop Stage B, follow "Changing approved architecture" in
  `__SPECKIT_COMMAND_CC-ARCHITECTURE_DESIGN__`, pass the gate again, then resume.
- After Phase 1 re-evaluate gate item G10 (technical design consistent with the architecture): record `pass` with
  evidence in `architecture.md`, run the check with `--phase plan`, and fix every reported problem.

### Completion

In addition to the upstream completion report, list the architecture artifacts created or changed, the result of
each gate row, the approval state and the output of the check for the phase reached. State explicitly whether Stage A
and Stage B ran.

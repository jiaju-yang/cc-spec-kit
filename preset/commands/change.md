---
description: Plan a bug fix, enhancement or independent feature with component impact and incremental tasks
---

# Plan a change

Input: $ARGUMENTS

Planning only. Never edit production code, test code or deployment configuration. Do not run
`__SPECKIT_COMMAND_IMPLEMENT__` or convergence. Never commit, push or switch branches.
Use the installed command instructions below as stages, not shell commands. Carry the same
feature path, requested delta, exclusions, evidence and approvals through every stage.
Do not run setup or hooks that reset files, change branches or select a different feature.
If a required instruction is unavailable or cannot run safely, stop and report the blocker.

## Resolve the baseline

Read the constitution, registry, invariants and relevant feature specs. Prefer an explicit
feature path over inferred context. Match the request to requirements and acceptance scenarios,
not just the current branch. If the target or intended outcome is ambiguous, ask before writing.
Read the selected feature's impact, architecture, plan, checklists, tasks, component specs,
contracts and relevant implementation evidence. Preserve unrelated edits. Compare the requested
outcome with both documented and implemented behavior. If already satisfied with evidence and
no remaining work, report a no-op. On resume, reuse existing amendments, checklist items and
tasks for this delta. Never duplicate them or infer approval from a previous revision.

## Select the smallest route

- **Bug fix**: behavior contradicts an unchanged requirement. Preserve the spec. Identify
  the failing scenario and plan regression coverage. Skip design and checklist generation
  only if the existing design still applies and no new risk or requirement arose.
- **Enhancement**: revise only affected passages of the existing spec using
  `__SPECKIT_COMMAND_SPECIFY__` authoring rules in place. Preserve stable IDs and unrelated
  scenarios. State changed acceptance criteria. Do not scaffold a new feature.
- **Independent feature**: use `__SPECKIT_COMMAND_SPECIFY__` for a fresh feature directory
  on the current branch. Never overwrite an existing directory. Follow the full planning
  stages below, including initial architecture design and checklist generation.

For unresolved consequential choices use `__SPECKIT_COMMAND_CLARIFY__` on this delta only.
Pause for answers before dependent changes. Keep component decisions out of the feature spec.

## Propagate and validate

1. Use `__SPECKIT_COMMAND_CC-ARCHITECTURE_IMPACT__` before editing approved architecture.
   Identify affected requirements, consumers, contracts, dependencies, invariants and tests.
   For existing features inspect stale allocations and current revisions. For new features
   record preliminary impact. If an existing baseline lacks required architecture evidence,
   stop and report what must be restored or designed.
2. Apply `__SPECKIT_COMMAND_PLAN__` Stage A via `__SPECKIT_COMMAND_CC-ARCHITECTURE_DESIGN__`.
   For existing designs use its amendment procedure only where needed. Record each amendment
   once, refresh impact and affected revisions, and retain unrelated approvals. Stop for
   human approval when required, including component, contract or dependency changes.
   Never self-approve. Run the architecture gate before Stage B. Update only affected technical
   design sections. Defer task propagation from the design procedure to step 4.
3. For new or changed requirements, architecture or risks, apply `__SPECKIT_COMMAND_CHECKLIST__`
   to the delta, including the architecture checklist. Preserve unrelated results and flag
   affected completed checks for renewed review. Resolve blocking gaps before task generation.
4. Run the plan gate even for a bug fix. Apply `__SPECKIT_COMMAND_TASKS__` trace and coverage
   rules. Preserve completed tasks and IDs. Revise only affected open work and append missing
   work with fresh IDs above the previous maximum, including regression and verification tasks.
   Never count old completion as proof of new behavior. If retired IDs invalidate historical
   traces, report the conflict rather than silently deleting history. Run the tasks gate.

For each gate execute
`python3 .specify/extensions/cc-architecture/scripts/check.py --root . --impact <feature-dir>/impact.json --phase <phase>`
with the resolved project-relative path and phase (`architecture`, `plan`, `tasks`) in order.
Stop on failure and report diagnostics. Do not bypass a gate on resume.

Report the route, feature path, skipped stages and reasons, affected components and contracts,
changed files, pending decisions, task IDs and actual gate results. Only after all gates pass
recommend `__SPECKIT_COMMAND_ANALYZE__` for the same feature. Stop before implementation.

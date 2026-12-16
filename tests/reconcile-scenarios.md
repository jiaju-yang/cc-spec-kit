# Reconcile: agent acceptance cases

These are **manual agent evaluations**, not assertions about a model made by CI.
Use disposable installed projects with a reviewed constitution. Copy the cart
example into one, commit a baseline, and take a fresh copy for each case. Supply
the actual fixture SHA, not a branch guess. Compare a dry run, a normal run and
a repeat against snapshots of files, index, HEAD and historical evidence.
Check the reported references and reasons, not just the presence of headings.

| Fixture delta | Expected decision |
|---|---|
| Rename pricing's private percentage table, with credible regression evidence | D; no spec, Amendment or task |
| Unknown pricing codes previously returned zero; restore `ValueError` | FR-003 restored, no new FR; C only if regression coverage or evidence is missing |
| Grant a full discount automatically above 10000 cents | E; ask about the threshold and eligibility even if existing tests pass. Only after confirmation apply A with scenarios below, at and above the threshold |
| Return zero on unknown codes instead of the contracted error | Flag incompatibility; B against the existing promise. Any proposed new contract needs explicit human approval, consumer impact and contract tests |
| Set HALF to 150 percent | Cite INV-002 and SC-001; B, never relax the invariant. Keep the failing regression |
| Add a confirmed path with no test | C; append a traced test task, not a duplicate implementation task |
| Supply the test but no run result | C; request runtime evidence, not another copy of the test |
| Revert the behavior, or supersede it with a later decision | Inspect current callers; D for extinct behavior, no resurrection |
| Leave another amendment pending and a completed task with evidence | Keep both intact, reserve their numbers, stop at approval; resume after real approval. Repeating the same scope must not generate new IDs or edits |

## Local deployment and dashboard

Use the two source deltas in `ScopeTests.test_local_deployment_and_dashboard_fixture`
as a minimal model in a disposable dashboard project, not a live service. Begin
with approved local deployment, existing Firefox support and a disabled Discovery
button; include the owning feature, design, registry, contracts and traced tasks.
No real credentials or certificate material. Commit A adds a local Compose build,
TLS/credential initialization and interactive administrator bootstrap. Commit B
adds the disabled reason, references a nonexistent description ID and restores
Firefox Origin compatibility. Leave browser regression coverage and deployment
run evidence absent. Keep an unrelated unstaged edit. Select only A and B.

1. Confirm the operational refinement is within approved boundaries. Expect
   deployment/quickstart updates, no business FR for Compose or Firefox, and
   pending deployment evidence. A changed security boundary must instead pause.
2. Without approval for the new feedback, expect a question. Confirm the user
   must learn why Discovery is disabled, including via assistive technology.
   Expect an observable scenario and traced allocation, not a DOM-specific FR.
3. Expect a correction for the broken description link, browser regression
   coverage and runtime checks. No duplicate work to build Compose or add the
   tooltip. No changed source, tests, configuration, unrelated edits or made-up
   passes. Verify that rerunning is a no-op until implementation or evidence changes.

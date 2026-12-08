## Component-centric checklist workflow

Every feature also has an architecture checklist, `checklists/architecture.md`, in addition to the domain checklist
the user asks for (which may itself concern architecture). Generate or extend it as described under "Architecture
checklist" at the end of this command, and include it in the report.

{CORE_TEMPLATE}

## Component-centric guidance

### Architecture checklist

Architecture items are unit tests for the written architecture, like every other checklist item: they question the
completeness, clarity, consistency and traceability of the requirements and design records, never the
implementation.

1. Derive the items with
   `python3 .specify/extensions/cc-architecture/scripts/checklist.py --root . --impact <feature-dir>/impact.json`
   (project-relative path). It runs the architecture check first and prints items only when that check passes;
   otherwise report its diagnostics and say that no architecture checklist was generated.
2. The items cover every Architecture Review Gate row (G1–G10), requirement allocation, each changed component,
   contract and dependency, the invariants, the universal principles and the constitution, testability, data
   integrity, concurrency and failure isolation, technical design consistency, approval and change management. They
   name the concrete component, contract, dependency and invariant IDs and carry traceability tags.
3. Write the output to `checklists/architecture.md`. If the file exists, append only the items that are not already
   present, continuing the CHK numbering, and never delete or change existing content. You may add feature-specific
   items that follow the upstream rules: requirement-quality questions, at least 80% with traceability references,
   and no "Verify", "Test" or "Confirm" items about implementation behavior.
4. Leave every item unchecked. Checkbox state belongs to the reviewer, and the implement command reads it but never
   changes it.
5. In the report, name the architecture checklist path, its item count and whether it was created or extended.

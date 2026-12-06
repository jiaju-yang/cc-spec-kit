---
description: Analyze and record feature component impact
---

# Analyze feature impact

Input: $ARGUMENTS

Read the feature spec, registry, relevant component specs, contracts and code.
Create or update the feature's `impact.json` with `version: 1`, a non-empty
`feature` identifier and `summary`, `components` containing objects with `id`,
`change` and an `evidence` array of project-relative file paths, and an
`unknowns` array. List each affected registered component and record unresolved
questions in `unknowns`. Distinguish observed facts from
assumptions and identify compatibility, system invariants and required human
approvals in the feature documents. Never claim an incomplete inventory is
complete.

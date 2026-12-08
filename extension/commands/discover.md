---
description: Discover existing components and gaps in an existing system
---

# Discover components

Input: $ARGUMENTS

Use this to inventory an existing system before or while adopting component architecture. It is code-driven. The
feature-driven discovery that is mandatory in Stage A of `__SPECKIT_COMMAND_PLAN__` is defined in
`__SPECKIT_COMMAND_CC-ARCHITECTURE_DESIGN__`; its discovery rules apply here as well.

Read `architecture/registry.json`, the component specs and contracts, `architecture/invariants.md`, and the relevant
code and tests. Report candidate boundaries, ownership, dependencies, invariants, evidence and unknowns.

- Group by cohesive responsibility and explicit boundary. Do not derive components from programming-language
  packages, database tables, API endpoints, infrastructure services or technical layers, and avoid fragmentation: a
  component may contain many modules, and it is not a service or deployment unit.
- Separate observed facts (cite files and tests) from assumptions. Do not infer a complete inventory from an
  incomplete registry; inventory one owned area at a time and record the unmodeled areas and uncertainties.
- This command is read-only. Propose registry entries, specs and contracts in the formats of
  `.specify/extensions/cc-architecture/templates/` for human review; they become canonical only through Stage A of a
  feature, with its gate and approval.
- Do not silently invent business decisions or modify unrelated components.

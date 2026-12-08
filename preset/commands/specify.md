## Component-centric guidance

The specification states WHAT the system must do and why. It must not prescribe internal component architecture
(components, modules, dependencies or technology); component design is decided later, in Stage A of the plan
(`__SPECKIT_COMMAND_CC-ARCHITECTURE_DESIGN__`).

- Give every functional requirement (`FR-###`), acceptance scenario (numbered under its user story) and success
  criterion (`SC-###`) a stable ID and keep each unambiguous. The architecture, tasks and checklists trace to these
  IDs, and changing a requirement after the architecture is approved triggers an impact analysis.
- Consult `architecture/registry.json` and the referenced component specs, contracts and invariants only to record
  constraints the feature must respect (contracts that must stay compatible, existing ownership, invariants) and
  architecture-relevant unknowns, in the specification's Component impact section. Do not name, create or assign
  components there.
- Use `__SPECKIT_COMMAND_CC-ARCHITECTURE_IMPACT__` to record the preliminary impact; do not assume missing
  architecture is verified. Request a human decision on material business or architecture choices.

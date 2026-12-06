# Component architecture principles

- **Components as architecture units**: A component has a clear responsibility
  and ownership; a feature is a delivery unit, not necessarily a component.
- **Explicit public contracts**: Describe responsibilities, inputs, outputs,
  behavior, error semantics and constraints as applicable. Depend on public
  contracts, not another component's internal implementation.
- **Controlled dependencies**: Declare and review dependencies and avoid
  cycles. Use dependency inversion when appropriate and make dependency rules
  verifiable by suitable means.
- **Independent and integrated testing**: Components should be independently
  testable, preferably through observable behavior; test relevant interactions
  across component boundaries as well.
- **Cohesion and clear responsibility**: Keep related behavior together and
  responsibilities understandable; avoid splitting components without a
  meaningful boundary.

Assess each feature's component impact and preserve existing architectural
invariants. Adopt incrementally for existing systems: record unmodeled areas
and uncertainties instead of claiming complete coverage.

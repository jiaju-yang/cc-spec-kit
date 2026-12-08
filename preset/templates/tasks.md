## Component verification

<!--
  Tasks are component-oriented and traceable. Within each user story phase, group tasks by component. Every
  task of a user story, and every task whose files fall inside a registered component's path, adds one
  indented Trace line directly below it:

  - [ ] T012 [US1] Implement cart.total in src/cart/__init__.py
    - Trace: component=cart; contract=cart.total; covers=FR-001, US1-AS1

  component: registered component ID(s). contract: <component>.<entry> contract ID(s), or `internal` when no
  contract is touched. covers: requirement, acceptance scenario or success criterion IDs from the feature
  spec. test: component | contract | integration, only on tasks that write tests of that level. A task that
  names several components must name the contracts through which they interact; do not change a component
  that the Trace does not list.
-->

Include tasks to update the canonical architecture artifacts under architecture/ (registry status, component
specs, contracts, invariants), to implement and test every contract change, to record impact evidence in the
feature's impact.json, and to run the architecture check. Include at least one component test task per changed
component, one contract test task per new or changed contract and one integration test task per added dependency.
Identify human review for consequential decisions.

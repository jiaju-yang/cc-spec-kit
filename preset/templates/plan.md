<!--
  MANDATORY ORDER: this plan has two stages, and technical design must not come first.

  Stage A, Architecture Design, and its Architecture Review Gate are completed BEFORE anything below is filled in:
  the Summary, the Technical Context, the Constitution Check, research, the design artifacts and the "Technical
  design (Stage B)" section all belong to Stage B. Perform Stage A now with the cc-architecture design command
  (skill speckit-cc-architecture-design) or, if you cannot invoke it, by following
  .specify/extensions/cc-architecture/commands/design.md. Stage A produces this feature's architecture.md, the
  canonical component specs, contracts, registry and invariants, and the gate result.

  Stage B may start only when
    python3 .specify/extensions/cc-architecture/scripts/check.py --root . --impact <feature-dir>/impact.json --phase architecture
  passes and the Approval line of architecture.md records approval by a human, or "not required". Never record a
  human's approval yourself. If the gate has not passed or approval is pending, stop and report it; do not fill
  the Technical Context, choose technologies or run technical research.
-->

{CORE_TEMPLATE}

## Technical design (Stage B)

<!--
  Stage B of the plan. Start only after this feature's architecture.md exists, its Architecture Review Gate has
  passed and the human approval is recorded there. Technical decisions must respect the component architecture:
  do not redefine component responsibilities, add dependencies between components or bypass component
  contracts. If a technical finding requires an architecture change, stop and follow the amendment procedure of
  the plan command instead of working around it. Link to architecture/registry.json and the component specs and
  contracts instead of copying them. Write "N/A — <reason>" where a topic does not apply, and replace every
  TODO(...) marker.
-->

**Architecture record**: [architecture.md](architecture.md)

### Technology selection

<!-- Technology choices and their justification, per component where they differ. Technical Context and research.md hold the details; summarize them here. -->

TODO(technology)

### Component implementation strategy

<!-- One row per changed component: how it is built internally and how that honors its contract. -->

| Component | Approach | Contract compliance |
|-----------|----------|---------------------|
| TODO(component) | TODO(approach) | TODO(contract-compliance) |

### Data and persistence

<!-- Data models and storage. Entities must be owned by the component the architecture assigns them to; data-model.md holds the details. -->

TODO(data)

### API and integration

<!-- External interfaces and integrations. The contracts/ directory holds external interface contracts only; component contracts live in architecture/components. -->

TODO(api)

### Infrastructure and deployment

TODO(infrastructure)

### Configuration and secrets

TODO(configuration)

### Observability

TODO(observability)

### Security

TODO(security)

### Migration and compatibility

TODO(migration)

### Architecture consistency

<!-- Re-evaluate Architecture Review Gate item G10 after the technical design: attribute every decision to a component, confirm no contract is bypassed and no dependency was added, then record the result in architecture.md. -->

TODO(consistency)

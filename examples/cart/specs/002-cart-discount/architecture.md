# Architecture Design: Cart discount

- **Feature**: `002-cart-discount`
- **Spec**: [spec.md](spec.md)
- **Impact**: [impact.json](impact.json)

## Requirement allocation

| Item | Rev | Components | Contracts | Planned tests | Notes |
|------|-----|------------|-----------|---------------|-------|
| FR-001 | bdace98e | pricing | pricing.discount | Contract tests for each code, rounding down and rejected codes | |
| FR-002 | 57b486f3 | cart, pricing | cart.total-with-discount, pricing.discount | Cart component test with a pricing double; cart to pricing integration test | |
| FR-003 | ad392f45 | cart, pricing | cart.total-with-discount, pricing.discount | Contract tests for rejected codes on both sides; integration test | |
| SC-001 | 5624585b | cart, pricing | cart.total-with-discount, pricing.discount | Bounds asserted in the integration test and the pricing contract tests | |
| US1-AS1 | cc99b9a3 | cart, pricing | cart.total-with-discount, pricing.discount | Integration test with SAVE10 on 1000 cents | |
| US1-AS2 | 7c6ed4b6 | cart, pricing | cart.total-with-discount, pricing.discount | Integration test with an unknown code | |
| US1-AS3 | b4a8de65 | cart, pricing | cart.total-with-discount, pricing.discount | Cart component test with an empty cart and a pricing double | |

## Component discovery

### Responsibilities identified

- Calculating a cart total from validated lines: already owned by the cart component.
- Combining the cart total with a discount (FR-002): a cart responsibility, because the discounted total is a kind of cart total.
- Deciding what a discount code is worth and which codes are valid (FR-001, FR-003): a new responsibility. It has its own rules, its own data (the code table) and a different reason to change than cart totals.
- No external integration is involved; the code table is internal data for now.

### Candidates considered

- Put the code table and percentage rule in cart: rejected, because cart would then own two unrelated reasons to change (line validation and promotion rules) and every future promotion rule would have to be tested through the cart.
- A new pricing component owning codes and discount rules, consumed by cart through one contract entry: accepted.
- A separate "discounted cart" component that depends on cart and pricing: rejected as premature fragmentation; it would own no rule or data of its own.
- A discount service with its own deployment: rejected; a component is not a deployment unit, and nothing here requires one.

### Boundary justification

Two components, each with one cohesive responsibility: cart owns cart lines and totals; pricing owns discount codes and
rules. The boundary follows data ownership (the code table) and independent change, not packages or layers. Cart
depends on pricing through exactly one contract entry; pricing depends on nothing and may never depend on cart. Both
modules can be tested alone, and one more component would own nothing.

## Component decomposition

| Component | Change | Rationale |
|-----------|--------|-----------|
| cart | contract-change | Gains the contract entry total-with-discount and a dependency on pricing; cart.total is unchanged. |
| pricing | new | Owns discount codes and the discount rule behind the new contract entry discount. |

## Contract changes

| Contract | Change | Compatibility |
|----------|--------|---------------|
| cart.total-with-discount | new | Additive; consumers of cart.total are unaffected. |
| pricing.discount | new | New contract with no existing consumers. |

## Dependency analysis

### Dependency changes

| From | To | Change | Contracts |
|------|----|--------|-----------|
| cart | pricing | add | pricing.discount |

### Allowed and forbidden interactions

The policy allows cart to depend on pricing and nothing else. Pricing may not depend on any component, and the
registry records the edge pricing to cart as explicitly forbidden so that a future change cannot loosen it without
failing the architecture check.

### Cycle analysis

The only edge is cart to pricing. A cycle could arise only if pricing started to consult the cart, for example to
read cart contents when computing a discount; that edge is forbidden. A cart-aware promotion would receive the
relevant subtotal through the pricing contract instead.

### Graph

```mermaid
graph TD
  cart["cart"]
  pricing["pricing"]
  cart --> pricing
  %% forbidden: pricing -> cart
```

## Invariants

| Invariant | Relation | Notes |
|-----------|----------|-------|
| INV-001 | preserved | Totals stay non-negative integer cents, including discounted totals. |
| INV-002 | introduced | A discount never exceeds its subtotal. |
| INV-003 | introduced | Cart depends on pricing only through pricing.discount; pricing never depends on cart. |

## Test strategy

### Component and contract tests

| Component | Plan |
|-----------|------|
| cart | Component and contract tests in tests/test_cart_discount.py with pricing replaced by a test double; see the cart spec Testability section. |
| pricing | Component and contract tests in tests/test_pricing.py; the component needs no test doubles; see the pricing spec Testability section. |

### Integration tests

| Dependency | Plan |
|------------|------|
| cart -> pricing | tests/test_cart_pricing.py calls the real pricing component through the cart contract for a granted code, a rejected code and an empty cart. |

## Architecture Review Gate

| ID | Criterion | Result | Evidence |
|----|-----------|--------|----------|
| G1 | All relevant system responsibilities have been considered | pass | Every FR and acceptance scenario is allocated; discovery also covered code ownership and data, not only the named requirements. |
| G2 | Component boundaries are explicit and justified | pass | Component discovery and the boundary justification; both specs state what each component owns and does not own. |
| G3 | Every component has a defined responsibility | pass | Cart and pricing specs, Purpose and Responsibilities sections. |
| G4 | Component contracts are sufficiently specified | pass | cart.total-with-discount and pricing.discount define every contract field; the architecture check validates them. |
| G5 | Dependency directions are documented and valid | pass | One edge, cart to pricing, recorded in the registry, the cart spec and the dependency changes table. |
| G6 | No circular or forbidden dependencies exist | pass | The registry check finds no cycle; pricing to cart is explicitly forbidden. |
| G7 | Universal Architecture Principles are respected | pass | Principle review below; no exceptions. |
| G8 | Independent testability has been addressed | pass | Both components have isolated test strategies; cart uses a pricing test double; one integration test covers the edge. |
| G9 | Data integrity, atomicity, concurrency and failure isolation have been considered where relevant | pass | Both contracts state atomicity and concurrency; a rejected code fails the call and never yields a partial total; pricing failures cannot affect unrelated components. |
| G10 | Technical design is consistent with the architecture | pass | plan.md Technical design (Stage B) attributes every technical decision to a component and keeps cart's use of pricing within pricing.discount. |

### Principle review

| Principle | Result | Evidence |
|-----------|--------|----------|
| Components as architecture units | pass | Cart and pricing each own a responsibility and data; the feature is not a component. |
| Explicit public contracts | pass | cart.total-with-discount and pricing.discount; cart calls pricing only through its contract. |
| Controlled dependencies | pass | One declared, allowed edge; the reverse edge is forbidden; no cycle. |
| Independent and integrated testing | pass | Component and contract tests per component plus one cart to pricing integration test. |
| Cohesion and clear responsibility | pass | No component split without a boundary; a discount-only component was rejected as fragmentation. |
| Correctness and reliability | pass | INV-002 and the atomicity statements in both contracts. |
| Explicit failure semantics | pass | Rejected codes and invalid input raise ValueError and never return a partial or undiscounted total. |
| Maintainability and evolution | pass | cart.total is unchanged; new promotion rules extend pricing only. |
| Human-directed AI development | pass | New component, contracts and dependency are routed to a human through the Approval line below; this example fixture records an illustrative approval, not a real review. |

- **Gate result**: passed
- **Open issues**: none
- **Approval**: approved by example-fixture (illustrative record; no real human review took place) on 2026-12-08

## Amendments

| ID | Date | Trigger | Impact analysis | Components | Contracts | Tasks and tests | Approval |
|----|------|---------|-----------------|------------|-----------|-----------------|----------|
| A1 | 2026-12-08 | FR-001 clarified to state that discounts round down (an example of a minor requirement change) | Only pricing.discount's postcondition is affected: the rounding rule is now stated. cart.total-with-discount, the dependency and the invariants are unchanged. | pricing | pricing.discount | T002, T007 | not required (clarification; no boundary, contract or dependency change) |

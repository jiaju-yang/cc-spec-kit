# Implementation Plan: Cart discount

**Branch**: `002-cart-discount` | **Spec**: [spec.md](spec.md)

## Summary

Shoppers can apply a percentage discount code to the cart total. The cart component gains a contract entry that
combines its total with the discount granted by a new pricing component.

## Technical Context

**Language/Version**: Python 3.11

**Primary Dependencies**: Python standard library only

**Storage**: N/A (the code table is a constant in the pricing module)

**Testing**: unittest, with unittest.mock for the pricing test double

**Target Platform**: Any platform that runs Python 3.11

**Project Type**: Library

**Performance Goals**: N/A

**Constraints**: Integer cents only; no floating point

**Scale/Scope**: Two components in one source tree

## Constitution Check

The example project has no constitution file; the Architecture Review Gate was evaluated against the installed
universal principles only.

## Project Structure

```text
specs/002-cart-discount/
├── spec.md
├── architecture.md
├── plan.md
├── tasks.md
└── impact.json

src/
├── cart/
└── pricing/

tests/
├── test_cart_discount.py
├── test_pricing.py
└── test_cart_pricing.py
```

**Structure Decision**: One package per component under `src/`, matching the registry paths.

## Technical design (Stage B)

**Architecture record**: [architecture.md](architecture.md); this design takes its components, contracts and
dependencies as given.

### Technology selection

Python 3.11 and its standard library; no third-party dependency is needed for integer arithmetic or lookups.

### Component implementation strategy

| Component | Approach | Contract compliance |
|-----------|----------|---------------------|
| pricing | A module-level table maps each code to a whole percent; `discount` validates the subtotal and the code, then returns the subtotal times the percent, divided by 100 and rounded down. | Implements pricing.discount exactly, raising ValueError for any rejected input. |
| cart | `total_with_discount` computes `total(lines)`, calls `pricing.discount` once and subtracts the result. | Implements cart.total-with-discount; consults pricing only through pricing.discount and lets its ValueError propagate. |

### Data and persistence

N/A — the code table is an in-memory constant owned by pricing; no persistence is needed yet.

### API and integration

In-process function calls only. There are no external interfaces, so no `contracts/` directory is produced; the
component contracts live in `architecture/components/`.

### Infrastructure and deployment

N/A — both components are plain modules in one deployable unit.

### Configuration and secrets

N/A — codes are constants in the example. A real deployment would load them from configuration owned by pricing.

### Observability

N/A — the example emits no logs or metrics; callers observe errors through ValueError.

### Security

Codes are case-sensitive and matched exactly; malformed input is rejected rather than interpreted. Discount codes
are not secrets in this example.

### Migration and compatibility

`cart.total` is unchanged and the new entry is additive, so existing callers are unaffected. No data migration is
needed.

### Architecture consistency

Gate item G10 passes: every decision above is attributed to a component, pricing is reached only through
pricing.discount, and no decision redefines a responsibility or adds a dependency.

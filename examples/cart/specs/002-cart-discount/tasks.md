# Tasks: Cart discount

**Input**: Design documents from `specs/002-cart-discount/`

**Prerequisites**: plan.md, spec.md, architecture.md (approved), impact.json

## Phase 1: Setup

- [x] T001 Create the package directory src/pricing/ for the pricing component
  - Trace: component=pricing; contract=internal

## Phase 3: User Story 1 - Apply a discount code (Priority: P1) 🎯 MVP

**Goal**: A shopper can see the discounted total for a valid code and gets an error for an invalid one.

**Independent Test**: Run the three test files below; they need no other setup.

### Tests for User Story 1

- [x] T002 [P] [US1] Contract test for pricing.discount (each code, rounding down, rejected codes and subtotals) in tests/test_pricing.py
  - Trace: component=pricing; contract=pricing.discount; covers=FR-001, FR-003, SC-001; test=contract
- [x] T003 [P] [US1] Component test that pricing works alone, with no other component loaded, in tests/test_pricing.py
  - Trace: component=pricing; contract=pricing.discount; covers=FR-001; test=component
- [x] T004 [P] [US1] Component test for cart total_with_discount with pricing replaced by a test double in tests/test_cart_discount.py
  - Trace: component=cart; contract=cart.total-with-discount; covers=FR-002, US1-AS3; test=component
- [x] T005 [P] [US1] Contract test for cart.total-with-discount (granted discount, rejected code, invalid lines) in tests/test_cart_discount.py
  - Trace: component=cart; contract=cart.total-with-discount; covers=FR-002, FR-003; test=contract
- [x] T006 [US1] Integration test across the cart to pricing boundary with the real pricing component in tests/test_cart_pricing.py
  - Trace: component=cart, pricing; contract=cart.total-with-discount, pricing.discount; covers=US1-AS1, US1-AS2, US1-AS3, SC-001; test=integration

### Implementation for User Story 1

- [x] T007 [US1] Implement pricing.discount in src/pricing/__init__.py
  - Trace: component=pricing; contract=pricing.discount; covers=FR-001, FR-003, SC-001
- [x] T008 [US1] Implement cart.total-with-discount in src/cart/__init__.py, consulting pricing only through pricing.discount
  - Trace: component=cart; contract=cart.total-with-discount; covers=FR-002, FR-003, US1-AS1, US1-AS2, US1-AS3

## Phase N: Component verification

- [x] T009 Mark pricing active, record the cart to pricing dependency and update the specs, contracts and invariants under architecture/
  - Trace: component=cart, pricing; contract=cart.total-with-discount, pricing.discount
- [x] T010 Record impact evidence in specs/002-cart-discount/impact.json and run the architecture check with python3 extension/scripts/check.py
  - Trace: component=cart, pricing; contract=cart.total-with-discount, pricing.discount

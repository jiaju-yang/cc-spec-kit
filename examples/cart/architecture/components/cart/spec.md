# Cart component

- **ID**: `cart`

## Purpose

Own cart line validation and the cart total, so every consumer sees one consistent definition of what a valid
cart is and what it costs.

## Responsibilities

- Validate cart lines (price in cents and quantity).
- Calculate the cart total in integer cents.
- Calculate the discounted total by combining the cart total with the discount that pricing grants.

## Scope

### Owns

- The rules for a valid cart line and the definition of a cart total and a discounted total.
- Invariant INV-001: cart prices and totals are non-negative integer cents.

### Does not own

- Discount codes and discount rules; the pricing component owns them.
- Catalog prices, taxes, currency conversion, persistence, presentation and checkout; no component owns these yet.

## Domain concepts

- Cart line: a (price in cents, quantity) pair.
- Cart total: the sum of price times quantity over all lines, in integer cents.
- Discounted total: the cart total minus the discount pricing grants for a code.

## Requirements

- `001-cart-total`: FR-001, FR-002, FR-003.
- `002-cart-discount`: FR-002, FR-003.

## Dependencies

### Component dependencies

- `pricing` — uses `pricing.discount` to learn the discount for a subtotal and a code.

### External dependencies

None.

## Testability

### Component tests

Call `total` and `total_with_discount` with valid and invalid lines and assert on the returned integers and the
raised errors. No other component is needed: pricing is replaced by a test double.

### Contract tests

One test per contract entry covers its inputs, outputs and every documented failure: `total` with empty, normal
and invalid lines; `total-with-discount` with a granted discount, a rejected code and invalid lines.

### Test boundaries

Inside: line validation, summation and combining the discount. Outside: how pricing decides a discount, which is
pricing's contract.

### Isolation and test doubles

The `pricing.discount` contract is replaced by a test double in component tests so cart tests never depend on
pricing's code.

### Integration tests

One test calls `total_with_discount` with the real pricing component and asserts the end-to-end result for a known
code and for an unknown code.

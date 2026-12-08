# Pricing component

- **ID**: `pricing`

## Purpose

Own discount codes and the rules that turn a code into a discount, so one place decides what a code is worth.

## Responsibilities

- Recognize valid discount codes and reject unknown or malformed ones.
- Compute the discount, in whole cents, that a code grants on a subtotal.

## Scope

### Owns

- The set of discount codes and the percentage each grants.
- Invariant INV-002: a discount never exceeds the subtotal it applies to.

### Does not own

- Cart lines, validation of cart lines and cart totals; the cart component owns them.
- Taxes, shipping, promotion schedules and where codes are stored; no component owns these yet.

## Domain concepts

- Discount code: a case-sensitive string that grants a percentage discount.
- Percentage discount: a whole percent of the subtotal, rounded down to whole cents.
- Subtotal: a non-negative integer number of cents supplied by the caller.

## Requirements

- `002-cart-discount`: FR-001, FR-003.

## Dependencies

### Component dependencies

None.

### External dependencies

None.

## Testability

### Component tests

Call `discount` directly with known codes and subtotals and assert on the returned cents. The component needs no
other component and no fixtures beyond its own code table.

### Contract tests

One test per documented behavior of `pricing.discount`: each granted percentage, rounding down, a zero subtotal,
an unknown code, a malformed code and an invalid subtotal.

### Test boundaries

Inside: the code table and the percentage rule. Outside: who calls `discount` and what they do with the result.

### Isolation and test doubles

None; the component has no dependencies.

### Integration tests

The cart-to-pricing integration test calls the real component through the cart contract and covers a granted code
and a rejected code.

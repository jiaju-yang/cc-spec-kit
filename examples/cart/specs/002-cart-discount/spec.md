# Feature Specification: Cart discount

**Feature Branch**: `002-cart-discount`

## User Scenarios & Testing

### User Story 1 - Apply a discount code (Priority: P1)

As a shopper, I can apply a discount code to my cart and see the discounted total.

**Independent Test**: Request the discounted total for a cart with a valid code, an unknown code and no lines.

**Acceptance Scenarios**:

1. **Given** a cart totaling 1000 cents and the code SAVE10, **When** the discounted total is requested, **Then** it is 900.
2. **Given** any cart and an unknown code, **When** the discounted total is requested, **Then** the code is rejected with an error and no total is returned.
3. **Given** an empty cart and a valid code, **When** the discounted total is requested, **Then** it is 0.

## Requirements

### Functional Requirements

- **FR-001**: The system MUST grant a percentage discount for each valid discount code, rounded down to whole cents.
- **FR-002**: The system MUST calculate the discounted total as the cart total minus the discount, in integer cents.
- **FR-003**: An unknown or malformed discount code MUST be rejected with an error rather than ignored.

## Success Criteria

### Measurable Outcomes

- **SC-001**: A discounted total is never negative and never exceeds the undiscounted total.

## Component impact

Preliminary, from the existing registry: the cart component owns cart totals and its contract `cart.total` must
stay compatible. No registered component owns discount codes. Component design is decided in Stage A of the plan
(`architecture.md`).

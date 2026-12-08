# System invariants

- **INV-001**: Cart prices and totals are non-negative integer cents.
  - Derived from: contract `cart.total` and the explicit public contracts principle
  - Verified by: tests/test_cart.py (component and contract tests)
- **INV-002**: A discount never exceeds the subtotal it applies to, so a discounted total stays between 0 and the undiscounted total.
  - Derived from: contract `pricing.discount` and the correctness and reliability principle
  - Verified by: tests/test_pricing.py (contract tests)
- **INV-003**: Cart reaches pricing only through the published contract `pricing.discount`, and pricing never depends on cart.
  - Derived from: the controlled dependencies principle
  - Verified by: the dependency policy in architecture/registry.json (architecture check) and tests/test_cart_pricing.py

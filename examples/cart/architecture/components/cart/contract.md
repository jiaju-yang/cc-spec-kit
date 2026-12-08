# Cart contract

- **Component**: `cart`

## total: Calculate the cart total

- **Inputs**: A sequence of `(price_cents, quantity)` integer pairs. Booleans are not accepted as integers.
- **Outputs**: The sum of price times quantity over all lines, as a non-negative integer number of cents. An empty sequence yields 0.
- **Preconditions**: Every price is a non-negative integer and every quantity is a strictly positive integer.
- **Postconditions**: The result is exactly the arithmetic sum; no line is skipped, rounded or coerced.
- **Errors and failure behavior**: An invalid price or quantity raises `ValueError` and no total is returned; nothing is partially computed.
- **Data ownership**: Owns no persistent data; the lines belong to the caller.
- **Interaction**: Synchronous in-process call.
- **Consistency and atomicity**: A single atomic computation with no state; either a total is returned or an error is raised.
- **Concurrency**: Pure and stateless, so concurrent calls are safe.

## total-with-discount: Calculate the discounted cart total

- **Inputs**: The same lines as `total` and a discount code string.
- **Outputs**: The cart total minus the discount that `pricing.discount` grants for that code, as a non-negative integer number of cents, never below 0 and never above the undiscounted total.
- **Preconditions**: The lines satisfy the preconditions of `total`.
- **Postconditions**: The result equals `total(lines)` minus the discount granted for the cart total; the undiscounted total is never returned in place of a rejected code.
- **Errors and failure behavior**: Invalid lines raise `ValueError`. A code that pricing rejects raises `ValueError`. In both cases no total is returned.
- **Data ownership**: Owns no persistent data; the code is owned by the caller and its meaning by pricing.
- **Interaction**: Synchronous in-process call that consults `pricing.discount` once.
- **Consistency and atomicity**: A single atomic computation; the subtotal and the discount are derived from the same lines and no partial result is observable.
- **Concurrency**: Stateless; concurrent calls are safe provided pricing's contract is.

# Pricing contract

- **Component**: `pricing`

## discount: Compute the discount a code grants

- **Inputs**: A subtotal as a non-negative integer number of cents (booleans are not integers) and a discount code string.
- **Outputs**: The discount in whole cents: the subtotal times the code's percentage, divided by 100 and rounded down. It is never negative and never greater than the subtotal.
- **Preconditions**: The subtotal is a non-negative integer.
- **Postconditions**: The result is deterministic for a given code and subtotal, and `subtotal - result` is between 0 and the subtotal.
- **Errors and failure behavior**: An unknown or malformed code raises `ValueError`; an invalid subtotal raises `ValueError`. No discount is returned in either case, so callers cannot mistake a rejection for a zero discount.
- **Data ownership**: Owns the discount code table. Callers never read or change it.
- **Interaction**: Synchronous in-process call.
- **Consistency and atomicity**: A single read of an immutable table; no partial result can be observed.
- **Concurrency**: Stateless and read-only, so concurrent calls are safe.

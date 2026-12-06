# Cart contract

`total(lines)` accepts `(price_cents, quantity)` integer pairs and returns the
sum in cents. Prices must be non-negative and quantities strictly positive;
invalid values raise `ValueError`. Booleans are not accepted as integers.

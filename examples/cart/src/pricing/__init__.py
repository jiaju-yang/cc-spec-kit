_PERCENT = {"SAVE10": 10, "HALF": 50}


def discount(subtotal_cents, code):
    if type(subtotal_cents) is not int or subtotal_cents < 0:
        raise ValueError("subtotal must be a non-negative integer number of cents")
    if not isinstance(code, str) or code not in _PERCENT:
        raise ValueError("unknown discount code")
    return subtotal_cents * _PERCENT[code] // 100

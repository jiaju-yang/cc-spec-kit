import pricing


def total(lines):
    result = 0
    for price, quantity in lines:
        if type(price) is not int or type(quantity) is not int or price < 0 or quantity <= 0:
            raise ValueError("price must be non-negative and quantity must be positive integers")
        result += price * quantity
    return result


def total_with_discount(lines, code):
    subtotal = total(lines)
    return subtotal - pricing.discount(subtotal, code)

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENT = Decimal("0.01")

def to_money(value):
    """Return value as a Decimal with 2 decimal places, or raise ValueError."""
    # 1. reject bools
    if isinstance(value, bool):
        raise ValueError("Boolean is not a valid money value.")

# 2. if it's a float, turn it into text with str()
    if isinstance(value, float):
        value = str(value)

    # 3. try Decimal(value); turn InvalidOperation / TypeError into ValueError
    try:
        dec = value if isinstance(value, Decimal) else Decimal(value)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"Invalid money value: {value!r}") from exc

    # 4. reject values that aren't finite
    if not dec.is_finite():
        raise ValueError(f"Non-finite money value: {value!r}")

    # 5. quantize to CENT with ROUND_HALF_UP
    return dec.quantize(CENT, rounding=ROUND_HALF_UP)
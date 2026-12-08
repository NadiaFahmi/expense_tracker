from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENT = Decimal("0.01")

def to_money(value):
    """Return value as a Decimal with 2 decimal places, or raise ValueError."""

    if isinstance(value, bool):
        raise ValueError("Boolean is not a valid money value.")

    if isinstance(value, float):
        value = str(value)

    try:
        dec = value if isinstance(value, Decimal) else Decimal(value)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"Invalid money value: {value!r}") from exc

    if not dec.is_finite():
        raise ValueError(f"Non-finite money value: {value!r}")

    return dec.quantize(CENT, rounding=ROUND_HALF_UP)
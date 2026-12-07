from decimal import Decimal
import pytest

from model.money import to_money

@pytest.mark.parametrize(
    "raw_value, expected",
    [
        (150, Decimal("150.00")),
        ("150.5", Decimal("150.50")),
        ("  12.30  ", Decimal("12.30")),
        (0.1, Decimal("0.10")),
        (2.675, Decimal("2.68")),
        (Decimal("2.675"), Decimal("2.68")),      # ROUND_HALF_UP
        (Decimal("3000"), Decimal("3000.00")),
        (-25, Decimal("-25.00")),
        (19.99, Decimal("19.99")),
        (10.004, Decimal("10.00")),
    ],
)

def test_to_money_valid(raw_value, expected):
    result = to_money(raw_value)
    assert result == expected
    assert isinstance(result, Decimal)

@pytest.mark.parametrize(
    "bad_value",
    [
        True,
        False,
        None,
        "not-a-number",
        "",
        "   ",
        "NaN",
        "Infinity",
        "-Infinity",
        float("nan"),
        float("inf"),
        float("-inf"),
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
        [10],
        {"amount": 10},
    ],
)
def test_to_money_invalid(bad_value):
    with pytest.raises(ValueError):
        to_money(bad_value)
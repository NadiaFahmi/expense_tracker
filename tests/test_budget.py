import pytest
from decimal import Decimal

from model.budget import Budget, Period, Status

@pytest.fixture
def budget():
    return Budget("Food", 5000)

def test_budget_defaults_and_id(budget):
    assert budget.name == "Food"
    assert budget.limit == Decimal("5000.00")
    assert budget.period == Period.MONTHLY
    assert budget.has_limit is True
    assert budget.id

def test_budget_without_limit():
    budget = Budget("Food")
    assert budget.name == "Food"
    assert budget.id
    assert budget.limit is None
    assert budget.has_limit is False


@pytest.mark.parametrize("bad_name", ["", "   "])
def test_budget_empty_name_raises(bad_name):
    with pytest.raises(ValueError, match="Budget name cannot be empty."):
        Budget(bad_name, 5000)

def test_limit_validated_when_set_later():
    b = Budget("Food", 3000)
    with pytest.raises(ValueError, match="Limit must be positive"):
        b.limit = -5
    assert b.limit == 3000                     # the old value is kept

@pytest.mark.parametrize("bad_limit", [0, -50])
def test_budget_non_positive_limit_raises(bad_limit):
    with pytest.raises(ValueError, match="Limit must be positive."):
        Budget("Food", bad_limit)

def test_remaining_budget(budget):
    assert budget.remaining(1000) == 4000
    assert budget.remaining(6000) == -1000


@pytest.mark.parametrize("spent,expected", [
    (3950, Status.OK),
    (4000, Status.WARNING),
    (5000, Status.WARNING),
    (5050, Status.OVER),
])
def test_budget_status_levels(budget,spent,expected):
    assert budget.status(spent) == expected



def test_no_limit_behavior():
    no_limit = Budget("Food")
    assert no_limit.has_limit is False
    assert no_limit.remaining(100) is None
    assert no_limit.percent_used(100) is None


def test_budget_without_limit_ok():
    no_limit = Budget("Food")
    assert no_limit.status(999999) == Status.OK

def test_period_from_text():
    assert Budget("Trip", 5000, "total").period == Period.TOTAL

def test_unknown_period_raises():
    with pytest.raises(ValueError):
        Budget("Trip", 5000, "weekly")

def test_period_validated_when_set_later():
    b = Budget("Food")
    with pytest.raises(ValueError):
        b.period = "weekly"

def test_percent_used_rounds_whole_number():
    b = Budget("Trip to Sharm", 5000, Period.TOTAL)
    assert b.percent_used(1000) == 20
    assert b.percent_used(4200) == 84

def test_to_dict_from_dict_preserves_data():
    b = Budget("Trip to Sharm", 5000, Period.TOTAL)
    data = b.to_dict()
    assert data["period"] == "total"

    restored = Budget.from_dict(data)
    assert restored.id == b.id
    assert restored.name == b.name
    assert restored.limit == b.limit
    assert restored.period == b.period

def test_repr_check():
    b = Budget("Trip to Sharm", 5000, Period.TOTAL)
    assert "Budget('Trip to Sharm', limit=Decimal('5000.00'), period=total)" in repr(b)



def test_equal_pots_have_same_hash():
    a = Budget("Food", 3000)
    b = Budget.from_dict(a.to_dict())
    assert a == b
    assert hash(a) == hash(b)
    assert len({a, b}) == 1

def test_budget_with_not_same_id(budget):
    other = Budget("Food", 5000)
    assert budget.id != other.id
    assert budget == Budget.from_dict(budget.to_dict())
    assert budget != other

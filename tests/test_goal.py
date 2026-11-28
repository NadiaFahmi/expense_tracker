

from datetime import date
from model.budget import Budget
import pytest

from model.goal import SavingsGoal
TODAY = date(2026, 11, 26)

@pytest.fixture
def laptop_goal():
    return SavingsGoal("Laptop",25000,"pot_main","2027-06-30")


def test_valid_goal_with_and_without_deadline(laptop_goal):

    assert laptop_goal.name == "Laptop"
    assert laptop_goal.target == 25000
    assert laptop_goal.budget_id == "pot_main"
    assert laptop_goal.deadline == date(2027,6,30)

    flexible= SavingsGoal("Laptop", 25000,"pot_main")
    assert flexible.deadline is None

@pytest.mark.parametrize(
    ("name", "target", "budget_id"),
    [
        ("", 25_000, "pot_main"),
        ("   ", 25_000, "pot_main"),
        ("Laptop", 0, "pot_main"),
        ("Laptop", -500, "pot_main"),
        ("Laptop", 25_000, ""),
        ("Laptop", 25_000, "   "),
        ("Laptop", 25_000, None),
    ],
)

def test_invalid_inputs_raise_value_error(name, target, budget_id):
    with pytest.raises(ValueError):
        SavingsGoal(name, target, budget_id)

def test_bad_deadline_format_raises_value_error():
    with pytest.raises(ValueError):
        SavingsGoal("Laptop", 25_000, "pot_main", deadline="30/06/2027")

def test_target_validated_when_set_later(laptop_goal):
    with pytest.raises(ValueError):
        laptop_goal.target = -1

def test_is_overdue():
    no_deadline = SavingsGoal("Open Goal", 10_000, "pot_main")
    assert no_deadline.is_overdue(0, TODAY) is False
    assert no_deadline.is_overdue(5_000, TODAY) is False

    past_goal = SavingsGoal("Course", 4_000, "pot_main", deadline="2026-10-01")
    assert past_goal.is_overdue(1_500, TODAY) is True
    assert past_goal.is_overdue(4_000, TODAY) is False


def test_deadline_can_be_written_back(laptop_goal):
    laptop_goal.deadline = laptop_goal.deadline
    assert laptop_goal.deadline == date(2027, 6, 30)

def test_remaining_and_percent_at_12000(laptop_goal):
    assert laptop_goal.remaining(12_000) == 13_000
    assert laptop_goal.percent(12_000) == 48

def test_saving_more_than_target(laptop_goal):
    assert laptop_goal.remaining(30_000) == 0
    assert laptop_goal.percent(30_000) == 100
    assert laptop_goal.is_reached(30_000) is True

def test_months_left(laptop_goal):
    assert laptop_goal.months_left(TODAY) == 7
    this_month_goal = SavingsGoal("Bills", 2_000, "pot_main", deadline="2026-11-30")
    assert this_month_goal.months_left(TODAY) == 0

    past_goal = SavingsGoal("Old Trip", 5_000, "pot_main", deadline="2026-08-15")
    assert past_goal.months_left(TODAY) == 0

def test_needed_per_month(laptop_goal):
    assert laptop_goal.needed_per_month(12_000, TODAY) == 1_858

    this_month_goal = SavingsGoal("Bills", 2_000, "pot_main", deadline="2026-11-30")
    assert this_month_goal.needed_per_month(500, TODAY) == 1_500

    assert laptop_goal.needed_per_month(25_000, TODAY) == 0
    assert laptop_goal.needed_per_month(27_000, TODAY) == 0

    no_deadline = SavingsGoal("Open Goal", 10_000, "pot_main")
    assert no_deadline.needed_per_month(2_000, TODAY) is None



def test_to_dict_from_dict_and_distinct_from_budget(laptop_goal):
    restored = SavingsGoal.from_dict(laptop_goal.to_dict())
    assert restored.id == laptop_goal.id
    assert restored.name == laptop_goal.name
    assert restored.target == laptop_goal.target
    assert restored.budget_id == laptop_goal.budget_id
    assert restored.deadline == laptop_goal.deadline
    assert restored == laptop_goal

    same_id_budget = Budget("Laptop Pot")
    same_id_budget.id = laptop_goal.id
    assert laptop_goal != same_id_budget






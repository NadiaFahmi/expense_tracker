import pytest

from model.transaction import Transaction
from services.tracker import ExpenseTracker
from model.budget import Budget, Period
from model.goal import SavingsGoal

@pytest.fixture
def main_pot():
    return Budget("Monthly Living", 3000)

@pytest.fixture
def sharm_pot():
    return Budget("Trip to Sharm", 5000, Period.TOTAL)


@pytest.fixture
def laptop(main_pot):
    return SavingsGoal("Laptop", 25000, main_pot.id, "2027-06-30")



def make(
    *,
    date,
    pot,
    kind,
    category,
    amount,
    goal_id=None,
    other_label="",
    note="",
):
    return Transaction(
        kind=kind,
        amount=amount,
        category=category,
        transaction_date=date,
        note=note,
        other_label=other_label,
        budget_id=pot.id,
        goal_id=goal_id,
    )


def test_tracker_pots_and_goals_nov_2026(main_pot, sharm_pot, laptop):
    txs = [
        make(date="2026-11-01", pot=main_pot, kind="income", category="Salary", amount=10_000),
        make(date="2026-11-05", pot=main_pot, kind="expense", category="Food", amount=2_000),
        make(date="2026-11-08", pot=main_pot, kind="expense", category="Transport", amount=510),
        make(date="2026-11-10", pot=main_pot, kind="saving", category="Savings", amount=1_500, goal_id=laptop.id),
        make(date="2026-10-10", pot=main_pot, kind="saving", category="Savings", amount=1_000, goal_id=laptop.id),
        make(date="2026-10-20", pot=main_pot, kind="expense", category="Food", amount=900),
        make(date="2026-10-01", pot=sharm_pot, kind="income", category="Gift", amount=5_000),
        make(date="2026-10-15", pot=sharm_pot, kind="expense", category="Transport", amount=400),
        make(date="2026-11-20", pot=sharm_pot, kind="expense", category="Other", other_label="Hotel", amount=1_800),
    ]

    tracker = ExpenseTracker(txs)

    assert tracker.spent(main_pot, 2026, 11) == 2_510
    assert tracker.left_to_spend(main_pot, 2026, 11) == 5_990
    assert tracker.spent(sharm_pot, 2026, 11) == 2_200
    assert tracker.left_to_spend(sharm_pot, 2026, 11) == 2_800
    assert tracker.saved_for_goal(laptop) == 2_500
    assert tracker.total_savings(2026, 11) == 1_500
    assert tracker.balance(2026, 11) == 4_190
    assert tracker.expenses_by_category(2026, 11) == {
        "Food": 2_000,
        "Transport": 510,
        "Hotel": 1_800,
    }

def test_transactions_for_requires_keywords():
    tracker = ExpenseTracker([])
    with pytest.raises(TypeError):
        tracker.transactions_for("expense")
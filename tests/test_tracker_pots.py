import pytest

from model.budget import Budget, Period, Status
from model.goal import SavingsGoal
from model.transaction import Transaction
from services.tracker import ExpenseTracker


def make(date, pot, kind, category, amount, **extra):
    return Transaction(kind, amount, category, transaction_date=date,
                       budget_id=pot.id, **extra)


@pytest.fixture
def main_pot():
    return Budget("Monthly Living", 3000)


@pytest.fixture
def sharm_pot():
    return Budget("Trip to Sharm", 5000, Period.TOTAL)


@pytest.fixture
def laptop(main_pot):
    return SavingsGoal("Laptop", 25000, main_pot.id, "2027-06-30")


@pytest.fixture
def tracker(main_pot, sharm_pot, laptop):
    return ExpenseTracker([
        make("2026-11-01", main_pot, "income", "Salary", 10_000),
        make("2026-11-05", main_pot, "expense", "Food", 2_000),
        make("2026-11-08", main_pot, "expense", "Transport", 510),
        make("2026-11-10", main_pot, "saving", "Savings", 1_500, goal_id=laptop.id),
        make("2026-10-10", main_pot, "saving", "Savings", 1_000, goal_id=laptop.id),
        make("2026-10-20", main_pot, "expense", "Food", 900),
        make("2026-10-01", sharm_pot, "income", "Gift", 5_000),
        make("2026-10-15", sharm_pot, "expense", "Transport", 400),
        make("2026-11-20", sharm_pot, "expense", "Other", 1_800, other_label="Hotel"),
    ])


# --- filtering ---------------------------------------------------------------

def test_no_filters_returns_everything(tracker):
    assert len(tracker.transactions_for()) == 9


def test_combined_filters(tracker, sharm_pot):
    assert len(tracker.transactions_for(kind="expense", budget_id=sharm_pot.id)) == 2


def test_filters_must_be_keywords(tracker):
    with pytest.raises(TypeError):
        tracker.transactions_for("expense")


# --- pots --------------------------------------------------------------------

def test_monthly_pot_counts_only_this_month(tracker, main_pot):
    assert tracker.spent(main_pot, 2026, 11) == 2_510
    assert main_pot.status(2_510) == Status.WARNING


def test_monthly_pot_left_to_spend_subtracts_savings(tracker, main_pot):
    assert tracker.left_to_spend(main_pot, 2026, 11) == 5_990


def test_total_pot_counts_all_time(tracker, sharm_pot):
    assert tracker.spent(sharm_pot, 2026, 11) == 2_200
    assert tracker.left_to_spend(sharm_pot, 2026, 11) == 2_800


def test_empty_pot(tracker):
    empty = Budget("Nothing yet", 1000)
    assert tracker.spent(empty, 2026, 11) == 0
    assert tracker.left_to_spend(empty, 2026, 11) == 0


# --- goals and savings -------------------------------------------------------

def test_saved_for_goal_counts_all_months(tracker, laptop):
    assert tracker.saved_for_goal(laptop) == 2_500


def test_goal_without_savings(tracker, main_pot):
    new_goal = SavingsGoal("Phone", 8000, main_pot.id)
    assert tracker.saved_for_goal(new_goal) == 0


def test_total_savings_for_month(tracker):
    assert tracker.total_savings(2026, 11) == 1_500


# --- whole month -------------------------------------------------------------

def test_balance_subtracts_savings(tracker):
    assert tracker.balance(2026, 11) == 4_190


def test_savings_are_not_spending(tracker):
    assert tracker.expenses_by_category(2026, 11) == {
        "Food": 2_000, "Transport": 510, "Hotel": 1_800}


from datetime import date
from decimal import Decimal
import json

import pytest

from model.budget import Budget, Period
from model.goal import SavingsGoal
from model.transaction import Transaction
from services.budget_manager import BudgetManager
from services.tracker import ExpenseTracker

TODAY = date(2026, 11, 26)


@pytest.fixture
def main_pot():
    return Budget("Monthly Living", 3000)


@pytest.fixture
def sharm_pot():
    return Budget("Trip to Sharm", 5000, Period.TOTAL)


@pytest.fixture
def laptop(main_pot):
    return SavingsGoal("Laptop", 25000, main_pot.id, "2027-06-30")

def make(*, date_str, pot, kind, category, amount, goal_id=None, other_label="", note=""):
    return Transaction(
        kind=kind,
        amount=amount,
        category=category,
        transaction_date=date_str,
        note=note,
        other_label=other_label,
        budget_id=pot.id,
        goal_id=goal_id,
    )

@pytest.fixture
def populated_manager(main_pot, sharm_pot, laptop):
    manager = BudgetManager(ExpenseTracker())
    manager.add_budget(main_pot)
    manager.add_budget(sharm_pot)
    manager.add_goal(laptop)

    txs = [
        make(date_str="2026-11-01", pot=main_pot, kind="income", category="Salary", amount=10_000),
        make(date_str="2026-11-05", pot=main_pot, kind="expense", category="Food", amount=2_000),
        make(date_str="2026-11-08", pot=main_pot, kind="expense", category="Transport", amount=510),
        make(date_str="2026-11-10", pot=main_pot, kind="saving", category="Savings", amount=1_500, goal_id=laptop.id),
        make(date_str="2026-10-10", pot=main_pot, kind="saving", category="Savings", amount=1_000, goal_id=laptop.id),
        make(date_str="2026-10-20", pot=main_pot, kind="expense", category="Food", amount=900),
        make(date_str="2026-10-01", pot=sharm_pot, kind="income", category="Gift", amount=5_000),
        make(date_str="2026-10-15", pot=sharm_pot, kind="expense", category="Transport", amount=400),
        make(date_str="2026-11-20", pot=sharm_pot, kind="expense", category="Other", other_label="Hotel", amount=1_800),
    ]
    for tx in txs:
        manager.add_transaction(tx)

    return manager

# -==================

def test_get_budget_unknown_id_raises():
    manager = BudgetManager()
    with pytest.raises(ValueError, match="Pot not found"):
        manager.get_budget("missing-id")

def test_add_goal_unknown_pot_raises():
    manager = BudgetManager()
    orphan_goal = SavingsGoal("Phone", 15000, "unknown-pot-id", "2027-05-01")
    with pytest.raises(ValueError):
        manager.add_goal(orphan_goal)

def test_add_transaction_unknown_pot_raises():
    manager = BudgetManager()
    tx = Transaction(
        kind="expense",
        amount=100,
        category="Food",
        transaction_date="2026-11-02",
        budget_id="unknown-pot-id",
    )
    with pytest.raises(ValueError):
        manager.add_transaction(tx)

def test_add_saving_unknown_goal_raises(main_pot):
    manager = BudgetManager()
    manager.add_budget(main_pot)
    tx = make(
        date_str="2026-11-03",
        pot=main_pot,
        kind="saving",
        category="Savings",
        amount=500,
        goal_id="unknown-goal-id",
    )
    with pytest.raises(ValueError):
        manager.add_transaction(tx)


def test_add_saving_goal_from_different_pot_raises(main_pot, sharm_pot, laptop):
    manager = BudgetManager()
    manager.add_budget(main_pot)
    manager.add_budget(sharm_pot)
    manager.add_goal(laptop)

    wrong_pot_saving = make(
        date_str="2026-11-04",
        pot=sharm_pot,
        kind="saving",
        category="Savings",
        amount=500,
        goal_id=laptop.id,
    )
    with pytest.raises(ValueError):
        manager.add_transaction(wrong_pot_saving)


def test_remove_budget_with_transactions_raises_and_unused_succeeds(populated_manager, main_pot):
    with pytest.raises(ValueError):
        populated_manager.remove_budget(main_pot.id)

    unused_pot = Budget("Emergency Buffer", 2000)
    populated_manager.add_budget(unused_pot)
    removed = populated_manager.remove_budget(unused_pot.id)

    assert removed.id == unused_pot.id
    with pytest.raises(ValueError, match="Pot not found"):
        populated_manager.get_budget(unused_pot.id)

def test_remove_pot_with_transactions_raises(populated_manager, sharm_pot):
    with pytest.raises(ValueError, match="transactions"):
        populated_manager.remove_budget(sharm_pot.id)


def test_remove_pot_with_goal_raises(populated_manager, main_pot):
    with pytest.raises(ValueError, match="goals"):
        populated_manager.remove_budget(main_pot.id)

# =====================

def test_manager_keeps_the_tracker_it_was_given():
    tracker = ExpenseTracker()
    manager = BudgetManager(tracker)
    assert manager.tracker is tracker

def test_pot_summary_monthly_living_nov(populated_manager, main_pot):
    summary = populated_manager.pot_summary(main_pot, 2026, 11)
    assert summary["spent"] == 2_510
    assert summary["remaining"] == 490
    assert summary["percent_used"] == 84
    assert summary["status"] == "warning"
    assert summary["left_to_spend"] == 5_990


def test_pot_summary_trip_to_sharm(populated_manager, sharm_pot):
    summary = populated_manager.pot_summary(sharm_pot, 2026, 11)
    assert summary["spent"] == 2_200
    assert summary["remaining"] == 2_800
    assert summary["percent_used"] == 44
    assert summary["status"] == "ok"
    assert summary["left_to_spend"] == 2_800


def test_goal_summary_laptop(populated_manager, laptop):
    summary = populated_manager.goal_summary(laptop, TODAY)
    assert summary["saved"] == 2_500
    assert summary["remaining"] == 22_500
    assert summary["percent"] == 10
    assert summary["months_left"] == 7
    assert summary["needed_per_month"] == 3_215
    assert summary["reached"] is False
    assert summary["overdue"] is False

def test_dashboard_summary_totals_and_json_serializable(populated_manager):
    dash = populated_manager.dashboard_summary(2026, 11, TODAY)
    assert dash["month"] == "2026-11"
    assert dash["totals"] == {
        "income": 10_000,
        "expenses": 4_310,
        "savings": 1_500,
        "left": 4_190,
    }
    serialized = json.dumps(dash, default=str)
    assert isinstance(serialized, str)


def test_empty_manager_dashboard():
    manager = BudgetManager()
    dash = manager.dashboard_summary(2026, 11, TODAY)
    assert dash["totals"] == {
        "income": 0,
        "expenses": 0,
        "savings": 0,
        "left": 0,
    }
    assert dash["pots"] == []
    assert dash["goals"] == []





import pytest
from decimal import Decimal

from model.transaction import Transaction
from services.tracker import ExpenseTracker


def make(kind, amount, category, date, **extra):
    """Create a test transaction in the main pot."""
    return Transaction(kind, amount, category, transaction_date=date,
                       budget_id="pot_main", **extra)


@pytest.fixture
def salary_nov():
    return make("income", 10000, "Salary", "2026-11-01")


@pytest.fixture
def tracker(salary_nov):
    """November: 10,000 income, 510 spent. October: 9,000 income, 500 spent."""
    return ExpenseTracker([
        salary_nov,
        make("expense", 300, "Food", "2026-11-05"),
        make("expense", 150, "Food", "2026-11-20"),
        make("expense", 60, "Other", "2026-11-12", other_label="Coffee"),
        make("income", 9000, "Salary", "2026-10-01"),
        make("expense", 500, "Bills", "2026-10-15"),
    ])


# --- creating and changing -------------------------------------------------

def test_new_tracker_is_empty():
    assert len(ExpenseTracker()) == 0


def test_two_trackers_do_not_share_a_list(salary_nov):
    a = ExpenseTracker()
    b = ExpenseTracker()
    a.add(salary_nov)
    assert len(a) == 1
    assert len(b) == 0


def test_add_increases_count(tracker):
    before = len(tracker)
    tracker.add(make("expense", 20, "Transport", "2026-11-21"))
    assert len(tracker) == before + 1


def test_remove_returns_the_transaction(tracker, salary_nov):
    removed = tracker.remove(salary_nov.id)
    assert removed is salary_nov
    assert salary_nov not in tracker.transactions


def test_remove_unknown_id_raises(tracker):
    before = len(tracker)
    with pytest.raises(ValueError, match="not found"):
        tracker.remove("no-such-id")
    assert len(tracker) == before


# --- ordering and filtering ------------------------------------------------

def test_newest_first(tracker):
    dates = [t.date for t in tracker.newest_first()]
    assert dates == sorted(dates, reverse=True)
    assert dates[0] == "2026-11-20"


def test_newest_first_does_not_change_original(tracker):
    original = list(tracker.transactions)
    tracker.newest_first()
    assert tracker.transactions == original


def test_for_month_returns_only_that_month(tracker):
    november = tracker.for_month(2026, 11)
    assert len(november) == 4
    assert all(t.date.startswith("2026-11") for t in november)


# --- totals ----------------------------------------------------------------

def test_monthly_totals(tracker):
    assert tracker.total_income(2026, 11) == 10000
    assert tracker.total_expenses(2026, 11) == 510
    assert tracker.balance(2026, 11) == 9490


def test_other_month_is_separate(tracker):
    assert tracker.balance(2026, 10) == 8500


def test_expenses_by_category(tracker):
    assert tracker.expenses_by_category(2026, 11) == {"Food": 450, "Coffee": 60}


def test_empty_month(tracker):
    assert tracker.total_income(2026, 12) == 0
    assert tracker.total_expenses(2026, 12) == 0
    assert tracker.balance(2026, 12) == 0
    assert tracker.expenses_by_category(2026, 12) == {}


def test_money_adds_up_exactly():
    tracker = ExpenseTracker([
        make("expense", "0.10", "Food", "2026-11-01"),
        make("expense", "0.20", "Food", "2026-11-02"),
    ])
    assert tracker.total_expenses(2026, 11) == Decimal("0.30")    # exact!


def test_empty_total_is_decimal():
    assert isinstance(ExpenseTracker().total_income(2026, 11), Decimal)
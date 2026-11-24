
import pytest

from services.tracker import ExpenseTracker
from model.transaction import Transaction

@pytest.fixture
def t1():
    return Transaction("income", 500, "Salary", transaction_date="2026-10-05")
@pytest.fixture
def t2():
    return Transaction("expense", 500, "Food",transaction_date="2026-11-22")
@pytest.fixture
def t3():
    return Transaction("income", 1500, "Gift", transaction_date="2026-11-23")
@pytest.fixture
def t4():
    return Transaction("expense", 80, "Other", other_label="Gym", transaction_date="2026-11-12")
@pytest.fixture
def t5():
    return Transaction("expense", 30, "Other", other_label="Gym", transaction_date="2026-11-15")

def test_add_transaction(t1,t2):
    tracker = ExpenseTracker([t1,t2])

    assert len(tracker.transactions) == 2
    assert tracker.transactions[0] == t1
    assert tracker.transactions[1] == t2

def test_add_traker(t1):
    tracker = ExpenseTracker([t1])
    tracker2= ExpenseTracker()
    assert len(tracker.transactions) == 1
    assert len(tracker2.transactions) == 0

def test_empty_tracker():
    tracker = ExpenseTracker()
    assert tracker.transactions == []

def test_add_transaction_increases_count(t1,t2):
    tracker = ExpenseTracker([t1])
    before = len(tracker.transactions)
    tracker.add_transaction(t2)
    assert len(tracker.transactions) == before + 1

def test_remove_returns_removed_transaction(t1,t2):
    tracker = ExpenseTracker([t1,t2])
    tracker.remove_transaction(t1.id)
    assert len(tracker.transactions) == 1
    assert t1 not in tracker.transactions

def test_remove_transaction_not_found(t1,t2):
    tracker = ExpenseTracker([t1,t2])
    with pytest.raises(ValueError, match="transaction id not found"):
        tracker.remove_transaction("wrong id")

def test_new_transaction_first(t1,t2):
    tracker = ExpenseTracker([t1,t2])
    t3=Transaction("income", 1000, "Salary",transaction_date="2026-11-23")
    tracker.add_transaction(t3)
    sorted_transactions = sorted(tracker.transactions, key=lambda t: t.date, reverse=True)
    assert len(sorted_transactions) == 3
    assert sorted_transactions[0] == t3

def test_year_month(t1,t2,t3):
    tracker = ExpenseTracker([t1,t2,t3])
    result = tracker.for_month(2026,11)
    assert len(result) == 2
    assert t1 not in result

def test_total_income_ignores_other_months(t1,t2,t3,t4,t5):
    tracker = ExpenseTracker([t1,t2,t3,t4,t5])
    result = tracker.total_income(2026,11)
    assert result == 1500

def test_total_expense_ignores_other_months(t1,t2,t3,t4,t5):
    tracker = ExpenseTracker([t1, t2, t3,t4,t5])
    result = tracker.total_expense(2026, 11)

    assert result == 610

def test_balance(t1,t2,t3,t4,t5):
    tracker = ExpenseTracker([t1,t2,t3,t4,t5])
    expense = tracker.total_expense(2026, 11)
    income= tracker.total_income(2026, 11)
    result = tracker.balance(2026, 11)
    assert result == income - expense
    assert result == 890

def test_balance_zero():
    tracker = ExpenseTracker([])
    result = tracker.balance(2026, 12)
    assert result == 0

def test_expense_by_category(t2,t3,t4,t5):
    tracker = ExpenseTracker([t2,t3,t4,t5])
    result = tracker.expense_by_category(2026,11)
    assert len(result) == 2
    assert result=={
        "Gym":110,
        "Food":500
    }



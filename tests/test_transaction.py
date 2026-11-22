import pytest
from datetime import date
from model.transaction import Transaction


def test_valid_expense():
    t = Transaction("expense", 100, "Shopping")
    assert t.kind == "expense"
    assert t.amount == 100
    assert t.category == "Shopping"

def test_valid_income():
    t= Transaction("income", 100, "Salary")
    assert t.kind == "income"
    assert t.amount == 100
    assert t.category == "Salary"

def test_wrong_kind():
    with pytest.raises(ValueError, match="Kind must be either 'income' or 'expense'"):
        Transaction("expenses", 100, "Salary")

@pytest.mark.parametrize("amount", [0, -10])
def test_failed_amount(amount):
    with pytest.raises(ValueError, match="Amount must be positive"):
        Transaction("income", amount, "Salary")

def test_wrong_category():
     with pytest.raises(ValueError, match="Invalid category 'Food' for income."):
        Transaction("income", 100, "Food")

@pytest.mark.parametrize("other_label", ["", "   "])
def test_other_without_label_raises(other_label):
    with pytest.raises(ValueError, match="describe"):
        Transaction("income", 100, "Other", other_label=other_label)

def test_other_label_strips_spaces():
    transaction = Transaction(
        "expense",
        150,
        "Other",
        other_label="Coffee ")
    assert transaction.other_label == "Coffee"

def test_other_label_returns_label():
    transaction = Transaction("expense", 100, "Other", other_label="Coffee")
    assert transaction.display_category() == "Coffee"

def test_today_date_with_none():
    transaction =Transaction("income", 100, "Salary")
    assert transaction.date == date.today().isoformat()

def test_bad_date_format_raises():
    custom_date="22/11/2026"
    with pytest.raises(ValueError, match="Date must be in YYYY-MM-DD format."):
        Transaction("income", 200, "Salary", custom_date)

def test_two_transactions_get_different_ids():
    t1 = Transaction("expense", 100, "Food")
    t2 = Transaction("income", 100, "Salary")
    assert t1.id != t2.id

def test_to_dict_from_dict_preserves_data():
    transaction = Transaction(
        "expense",
        150,
        "Other",
        other_label="Coffee",
        photo="coffee.jpg"
    )
    data = transaction.to_dict()
    restored_data = Transaction.from_dict(data)

    assert restored_data.id == transaction.id
    assert restored_data.amount == transaction.amount
    assert restored_data.category == transaction.category
    assert restored_data.other_label == transaction.other_label
    assert restored_data.photo == transaction.photo

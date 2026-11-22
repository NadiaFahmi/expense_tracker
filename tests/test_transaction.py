import pytest
from datetime import date
from model.transaction import Transaction


def test_valid_expense():
    Transaction("expense", 100, "Shopping")

def test_valid_income():
    Transaction("income", 100, "Salary")

def test_wrong_kind():
    with pytest.raises(ValueError, match="Kind must be either 'income' or 'expense'"):
        Transaction("expenses", 100, "Salary")
def test_failed_negative_amount():
    with pytest.raises(ValueError, match="Amount must be positive"):
        Transaction("income", -200, "Salary")

def test_wrong_category():
     with pytest.raises(ValueError, match="Invalid category 'Food' for income."):
        Transaction("income", 100, "Food")

def test_failed_other_category_whitespace():
    with pytest.raises(ValueError, match="other_label is required."):
        Transaction("income", 100, "Other",other_label="  ")

def test_other_label_returns_label():
    transaction = Transaction("expense", 100, "Other", other_label="Coffee")
    assert transaction.display_category() == "Coffee"

def test_today_date_with_none():
    transaction =Transaction("income", 100, "Salary")
    assert transaction.date == date.today().isoformat()

def test_test_non_custom_date_is_preserved():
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

import pytest
from datetime import date
from model.transaction import Transaction


def test_valid_expense():
    t = Transaction("expense", 100, "Shopping", budget_id="pot_main")
    assert t.kind == "expense"
    assert t.amount == 100.00
    assert t.category == "Shopping"
    assert t.budget_id == "pot_main"
    assert t.goal_id is None

def test_valid_income():
    t= Transaction("income", 100, "Salary", budget_id="pot_main")
    assert t.kind == "income"
    assert t.amount == 100
    assert t.category == "Salary"
    assert t.budget_id == "pot_main"
    assert t.goal_id is None

def test_valid_saving():
    t = Transaction(
        "saving",
        500,
        category="Savings",
        budget_id="pot_main",
        goal_id="goal_laptop",
    )
    assert t.kind == "saving"
    assert t.amount == 500
    assert t.category == "Savings"
    assert t.display_category() == "Savings"
    assert t.budget_id == "pot_main"
    assert t.goal_id == "goal_laptop"

def test_wrong_kind():
    with pytest.raises(ValueError, match="Kind must be one of"):
        Transaction("expenses", 100, "Salary", budget_id="pot_main")

@pytest.mark.parametrize("amount", [0, -10])
def test_failed_amount(amount):
    with pytest.raises(ValueError, match="Amount must be positive"):
        Transaction("income", amount, "Salary", budget_id="pot_main")

def test_wrong_category():
     with pytest.raises(ValueError, match="Invalid category 'Food' for income."):
        Transaction("income", 100, "Food", budget_id="pot_main")

@pytest.mark.parametrize("budget_id", [None, "", "   "])
def test_missing_or_empty_budget_id_raises(budget_id):
    with pytest.raises(ValueError, match="budget_id"):
        Transaction("expense", 100, "Food", budget_id=budget_id)

@pytest.mark.parametrize("goal_id", [None, "", "   "])
def test_saving_without_goal_id_raises(goal_id):
    with pytest.raises(ValueError, match="goal_id"):
        Transaction("saving", 250, category="Savings", budget_id="pot_main", goal_id=goal_id)

def test_non_saving_with_goal_id_raises():
    with pytest.raises(ValueError, match="goal_id"):
        Transaction("expense", 100, "Food", budget_id="pot_main", goal_id="goal_laptop")

@pytest.mark.parametrize("other_label", ["", "   "])
def test_other_without_label_raises(other_label):
    with pytest.raises(ValueError, match="describe"):
        Transaction("income", 100, "Other", budget_id="pot_main", other_label=other_label)

def test_other_label_strips_spaces():
    transaction = Transaction(
        "expense",
        150,
        "Other",
        budget_id="pot_main",
        other_label="Coffee ")
    assert transaction.other_label == "Coffee"

def test_other_label_returns_label():
    transaction = Transaction("expense", 100, "Other",budget_id="pot_main", other_label="Coffee")
    assert transaction.display_category() == "Coffee"

def test_today_date_with_none():
    transaction =Transaction("income", 100, "Salary", budget_id="pot_main")
    assert transaction.date == date.today().isoformat()

def test_bad_date_format_raises():
    custom_date="22/11/2026"
    with pytest.raises(ValueError, match="Date must be in YYYY-MM-DD format."):
        Transaction("income", 200, "Salary", custom_date, budget_id="pot_main")

def test_two_transactions_get_different_ids():
    t1 = Transaction("expense", 100, "Food", budget_id="pot_main")
    t2 = Transaction("income", 100, "Salary", budget_id="pot_main")
    assert t1.id != t2.id


@pytest.mark.parametrize(
    "bad_amount,match",
    [
        (True, None),
        (False, None),
        (None, None),
        ("abc", "Invalid money value"),
        ("", "Invalid money value"),
        ("   ", "Invalid money value"),
        (0, "positive"),
        (-50, "positive"),
    ],
)
def test_transaction_invalid_amount_raises_value_error(bad_amount, match):
    with pytest.raises(ValueError, match=match):
        Transaction(
            kind="expense",
            amount=bad_amount,
            category="Shopping",
            budget_id="pot_main",
        )


def test_to_dict_from_dict_preserves_data():
    transaction = Transaction(
        "saving",
        150,
        category="Savings",
        budget_id="pot_sharm",
        goal_id="goal_hotel",
        note="Hotel deposit",
        photo="receipt.jpg",
    )
    data = transaction.to_dict()
    restored_data = Transaction.from_dict(data)

    assert restored_data.id == transaction.id
    assert restored_data.kind == transaction.kind
    assert restored_data.amount == transaction.amount
    assert restored_data.category == transaction.category
    assert restored_data.budget_id == transaction.budget_id
    assert restored_data.goal_id == transaction.goal_id
    assert restored_data.note == transaction.note
    assert restored_data.photo == transaction.photo

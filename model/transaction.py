import uuid
from datetime import date
from model.money import to_money

EXPENSE_CATEGORIES = ("Food", "Transport", "Bills", "Shopping", "Health", "Other")
INCOME_CATEGORIES = ("Salary", "Gift", "Other")
SAVING_CATEGORIES = ("Savings",)
KINDS = ("income", "expense", "saving")


class Transaction:
    def __init__(self, kind, amount, category, transaction_date=None,
                 note="", other_label="", photo=None, budget_id=None, goal_id=None):
        """
        Create a transaction.
        budget_id is required.
        goal_id is required for saving transactions.
        """

        if kind not in KINDS:
            raise ValueError(f"Kind must be one of: {', '.join(KINDS)}.")
        amount = to_money(amount)
        if amount <= 0:
            raise ValueError("Amount must be positive.")
        if not budget_id or not str(budget_id).strip():
            raise ValueError("budget_id is required and cannot be empty.")

        if kind == "saving":
            if not goal_id or not str(goal_id).strip():
                raise ValueError("goal_id is required when kind is 'saving'.")
            if category is None:
                category = "Savings"
            elif category not in SAVING_CATEGORIES:
                raise ValueError("Saving transactions must use category 'Savings'.")
        else:
            if goal_id is not None:
                raise ValueError("goal_id is only allowed when kind is 'saving'.")

            allowed = EXPENSE_CATEGORIES if kind == "expense" else INCOME_CATEGORIES
            if category not in allowed:
                raise ValueError(f"Invalid category '{category}' for {kind}.")

        other_label = other_label.strip()
        if category == "Other" and not other_label:
            raise ValueError("Please describe the 'Other' category.")

        if transaction_date is None:
            transaction_date = date.today().isoformat()
        try:
            date.fromisoformat(transaction_date)
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format.") from None

        self.id = uuid.uuid4().hex
        self.kind = kind
        self.amount = amount
        self.category = category
        self.other_label = other_label
        self.date = transaction_date
        self.note = note.strip()
        self.photo = photo
        self.budget_id = str(budget_id).strip()
        self.goal_id = str(goal_id).strip() if goal_id is not None else None

    def display_category(self):
        return self.other_label if self.category == "Other" else self.category

    def __str__(self):
        return (f"{self.date}  {self.kind.capitalize():<8}"
                f"{self.display_category():<12}{self.amount:>10.2f} EGP")
    def __repr__(self):
        return self.__str__()

    def to_dict(self):
        return {"id": self.id,
                "kind": self.kind,
                "amount": str(self.amount),
                "category": self.category,
                "other_label": self.other_label,
                "date": self.date,
                "note": self.note,
                "photo": self.photo,
                "budget_id": self.budget_id,
                "goal_id": self.goal_id}

    @classmethod
    def from_dict(cls, data):
        t = cls(data["kind"],
                data["amount"],
                category=data.get("category"),
                transaction_date=data.get("date"),
                note=data.get("note", ""),
                other_label=data.get("other_label", ""),
                photo=data.get("photo"),
                budget_id=data.get("budget_id"),
                goal_id=data.get("goal_id")

                )
        if "id" in data:
            t.id = data["id"]
        return t
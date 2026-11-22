import uuid

from datetime import date


EXPENSE_CATEGORIES = ("Food", "Transport", "Bills", "Shopping", "Health", "Other")
INCOME_CATEGORIES = ("Salary", "Gift", "Other")

class Transaction:
    def __init__(self, kind, amount, category, transaction_date=None, note="", other_label="", photo=None):

        if kind not in ("income", "expense"):
            raise ValueError("Kind must be either 'income' or 'expense'")
        self.kind = kind

        if amount <= 0:
            raise ValueError("Amount must be positive")
        self.amount = amount

        if kind == "expense":
            allowed_categories = EXPENSE_CATEGORIES
        else:
            allowed_categories = INCOME_CATEGORIES

        if category not in allowed_categories:
            raise ValueError(f"Invalid category '{category}' for {kind}.")
        if category == "Other" and not other_label.strip():
            raise ValueError("other_label is required.")
        self.category = category

        if transaction_date is None:
            transaction_date = date.today().isoformat()
        try:
            date.fromisoformat(transaction_date)
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format.")
        self.date = transaction_date
        self.note = note
        self.other_label = other_label
        self.photo = photo
        self.id = uuid.uuid4().hex

    def display_category(self):
        if self.category == "Other":
            return self.other_label
        return self.category

    def __str__(self):
        return f"{self.kind} {self.display_category()} {self.amount}"


    def to_dict(self):
        return {
            "id": self.id,
            "kind": self.kind,
            "amount": self.amount,
            "category": self.category,
            "date": self.date,
            "note": self.note,
            "other_label": self.other_label,
            "photo": self.photo

        }

    @classmethod
    def from_dict(cls, data):
        transaction = cls(
            kind=data["kind"],
            amount=data["amount"],
            category=data["category"],
            transaction_date=data["date"],
            note=data.get("note", ""),
            other_label=data.get("other_label", ""),
            photo=data.get("photo")
        )

        transaction.id = data["id"]
        return transaction


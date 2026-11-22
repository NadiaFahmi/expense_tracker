import uuid
from datetime import date

EXPENSE_CATEGORIES = ("Food", "Transport", "Bills", "Shopping", "Health", "Other")
INCOME_CATEGORIES = ("Salary", "Gift", "Other")
KINDS = ("income", "expense")


class Transaction:
    def __init__(self, kind, amount, category, transaction_date=None,
                 note="", other_label="", photo=None):
        if kind not in KINDS:
            raise ValueError("Kind must be either 'income' or 'expense'.")
        if amount <= 0:
            raise ValueError("Amount must be positive.")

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

    def display_category(self):
        return self.other_label if self.category == "Other" else self.category

    def __str__(self):
        return (f"{self.date}  {self.kind.capitalize():<8}"
                f"{self.display_category():<12}{self.amount:>10.2f} EGP")

    def to_dict(self):
        return {"id": self.id, "kind": self.kind, "amount": self.amount,
                "category": self.category, "other_label": self.other_label,
                "date": self.date, "note": self.note, "photo": self.photo}

    @classmethod
    def from_dict(cls, data):
        t = cls(data["kind"], data["amount"], data["category"],
                transaction_date=data["date"],
                note=data.get("note", ""),
                other_label=data.get("other_label", ""),
                photo=data.get("photo"))
        t.id = data["id"]
        return t
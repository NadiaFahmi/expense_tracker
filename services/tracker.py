

class ExpenseTracker:
    """Holds all transactions and answers questions about them."""

    def __init__(self, transactions=None):
        self.transactions = list(transactions) if transactions else []

    def add(self, transaction):
        self.transactions.append(transaction)

    def remove(self, transaction_id):
        """Remove and return the transaction with this id."""
        for t in self.transactions:
            if t.id == transaction_id:
                self.transactions.remove(t)
                return t
        raise ValueError("Transaction not found.")

    def newest_first(self):
        """Return a new list, newest first. The original order is unchanged."""
        return sorted(self.transactions, key=lambda t: t.date, reverse=True)

    def for_month(self, year, month):
        prefix = f"{year}-{month:02d}"
        return [t for t in self.transactions if t.date.startswith(prefix)]

    def _total(self, kind, year, month):
        return sum(t.amount for t in self.for_month(year, month) if t.kind == kind)

    def total_income(self, year, month):
        return self._total("income", year, month)

    def total_expenses(self, year, month):
        return self._total("expense", year, month)

    def balance(self, year, month):
        """What's left this month: income minus expenses."""
        return self.total_income(year, month) - self.total_expenses(year, month)

    def expenses_by_category(self, year, month):
        totals = {}
        for t in self.for_month(year, month):
            if t.kind == "expense":
                name = t.display_category()
                totals[name] = totals.get(name, 0) + t.amount
        return totals

    def __len__(self):
        return len(self.transactions)
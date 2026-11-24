from model.transaction import Transaction


class ExpenseTracker:
    def __init__(self, transactions=None):
        self.transactions = list(transactions) if transactions else []

    def __str__(self):
        return f"transactions = {self.transactions}"

    def add_transaction(self, transaction):
        self.transactions.append(transaction)

    def remove_transaction(self, transaction_id):
        for t in self.transactions:
            if t.id == transaction_id:
                self.transactions.remove(t)
                return
        raise ValueError("transaction id not found")

    def newest_first(self):
        return sorted(self.transactions, key=lambda t: t.date, reverse=True)

    def for_month(self, year, month):
        prefix = f"{year}-{month:02d}"
        return [t for t in self.transactions if t.date.startswith(prefix)]

    def total_income(self, year, month):
        prefix = f"{year}-{month:02d}"
        return sum(
            t.amount for t in self.transactions
            if t.kind == "income" and t.date.startswith(prefix))

    def total_expense(self, year, month):
        prefix = f"{year}-{month:02d}"
        return sum(
            t.amount for t in self.transactions
            if t.kind == "expense" and t.date.startswith(prefix)
        )

    def balance(self, year, month):
        return self.total_income(year, month) - self.total_expense(year, month)

    def expense_by_category(self, year, month):
        prefix = f"{year}-{month:02d}"
        totals = {}
        for t in self.transactions:
            if t.kind == "expense" and t.date.startswith(prefix):
                category = t.display_category()
                totals[category] = totals.get(category, 0) + t.amount
        return totals


t1 = Transaction("expense", 50, "Food", transaction_date="2026-11-10")
t2 = Transaction("expense", 80, "Other", other_label="Gym", transaction_date="2026-10-12")
t3 = Transaction("expense", 30, "Other", other_label="Gym", transaction_date="2026-11-15")
tracker = ExpenseTracker([t1, t2, t3])
print(tracker.expense_by_category(2026, 11))
print(tracker.expense_by_category(2026, 10))







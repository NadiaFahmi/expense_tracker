from model.budget import Period
from decimal import Decimal


class ExpenseTracker:
    """Holds all transactions and answers questions about them."""

    def __init__(self, transactions=None):
        self.transactions = list(transactions) if transactions else []

    # --- changing -----------------------------------------------------------

    def add(self, transaction):
        self.transactions.append(transaction)

    def remove(self, transaction_id):
        """Remove and return the transaction with this id."""
        for t in self.transactions:
            if t.id == transaction_id:
                self.transactions.remove(t)
                return t
        raise ValueError("Transaction not found.")

    def __len__(self):
        return len(self.transactions)

    # --- finding ------------------------------------------------------------

    def transactions_for(self, *, kind=None, budget_id=None, goal_id=None,
                         year=None, month=None):
        """Return the transactions matching every filter that isn't None."""
        prefix = self._date_prefix(year, month)
        return [
            t for t in self.transactions
            if (kind is None or t.kind == kind)
            and (budget_id is None or t.budget_id == budget_id)
            and (goal_id is None or t.goal_id == goal_id)
            and t.date.startswith(prefix)
        ]

    def newest_first(self):
        """Return a new list, newest first. The original order is unchanged."""
        return sorted(self.transactions, key=lambda t: t.date, reverse=True)

    def for_month(self, year, month):
        return self.transactions_for(year=year, month=month)

    # --- monthly totals -----------------------------------------------------

    def total_income(self, year, month):
        return self._sum(self.transactions_for(kind="income", year=year, month=month))

    def total_expenses(self, year, month):
        return self._sum(self.transactions_for(kind="expense", year=year, month=month))

    def total_savings(self, year, month):
        return self._sum(self.transactions_for(kind="saving", year=year, month=month))

    def balance(self, year, month):
        """What's left this month: income minus expenses minus savings."""
        return (self.total_income(year, month)
                - self.total_expenses(year, month)
                - self.total_savings(year, month))

    def expenses_by_category(self, year, month):
        totals = {}
        for t in self.transactions_for(kind="expense", year=year, month=month):
            name = t.display_category()
            totals[name] = totals.get(name, Decimal("0")) + t.amount
        return totals

    # --- pots and goals -----------------------------------------------------

    def spent(self, budget, year, month):
        """Expenses in this pot: this month, or all time for a 'total' pot."""
        return self._pot_sum("expense", budget, year, month)

    def left_to_spend(self, budget, year, month):
        """The pot's income minus its expenses and savings."""
        return (self._pot_sum("income", budget, year, month)
                - self._pot_sum("expense", budget, year, month)
                - self._pot_sum("saving", budget, year, month))

    def saved_for_goal(self, goal):
        """Everything ever saved towards this goal."""
        return self._sum(self.transactions_for(kind="saving", goal_id=goal.id))

    # --- helpers ------------------------------------------------------------

    @staticmethod
    def _sum(transactions):

        return sum((t.amount for t in transactions), Decimal("0"))

    @staticmethod
    def _date_prefix(year, month):
        """'2026-11' for a month, '2026' for a year, '' for no filter."""
        if year is None:
            return ""
        if month is None:
            return f"{year}"
        return f"{year}-{month:02d}"

    def _pot_sum(self, kind, budget, year, month):
        if budget.period == Period.TOTAL:
            year, month = None, None          # a total pot covers all time
        return self._sum(self.transactions_for(
            kind=kind, budget_id=budget.id, year=year, month=month))
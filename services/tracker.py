from datetime import date
from model.budget import Period

class ExpenseTracker:
    """Holds all transactions and answers questions about them."""

    def __init__(self, transactions=None):
        self.transactions = list(transactions) if transactions else []

    def _sum(self, transactions):
        return sum((tx.amount for tx in transactions), 0)

    def _tx_date(self, tx):
        raw = getattr(tx, "transaction_date", getattr(tx, "date", None))
        if raw is None:
            return None
        if isinstance(raw, date):
            return raw
        return date.fromisoformat(raw)

    def transactions_for(
            self,
            *,
            kind=None,
            budget_id=None,
            goal_id=None,
            year=None,
            month=None,
    ):
        result = []
        for tx in self.transactions:
            if kind is not None and tx.kind != kind:
                continue
            if budget_id is not None and tx.budget_id != budget_id:
                continue
            if goal_id is not None and tx.goal_id != goal_id:
                continue

            if year is not None or month is not None:
                tx_date = self._tx_date(tx)
                if tx_date is None:
                    continue
                if year is not None and tx_date.year != year:
                    continue
                if month is not None and tx_date.month != month:
                    continue

            result.append(tx)
        return result

    def _period_filter(self, budget, year, month):
        if budget.period == Period.TOTAL:
            return {"year": None, "month": None}
        return {"year": year, "month": month}

    def total_income(self, year, month):
        return self._sum(
            self.transactions_for(kind="income", year=year, month=month)
        )

    def total_expenses(self, year, month):
        return self._sum(
            self.transactions_for(kind="expense", year=year, month=month)
        )

    def total_savings(self, year, month):
        return self._sum(
            self.transactions_for(kind="saving", year=year, month=month)
        )

    def balance(self, year, month):
        return (
                self.total_income(year, month)
                - self.total_expenses(year, month)
                - self.total_savings(year, month)
        )

    def spent(self, budget, year, month):
        period_kw = self._period_filter(budget, year, month)
        txs = self.transactions_for(
            kind="expense",
            budget_id=budget.id,
            **period_kw,
        )
        return self._sum(txs)

    def saved_for_goal(self, goal):
        txs = self.transactions_for(kind="saving", goal_id=goal.id)
        return self._sum(txs)

    def left_to_spend(self, budget, year, month):
        period_kw = self._period_filter(budget, year, month)
        income = self._sum(
            self.transactions_for(kind="income", budget_id=budget.id, **period_kw)
        )
        expenses = self._sum(
            self.transactions_for(kind="expense", budget_id=budget.id, **period_kw)
        )
        savings = self._sum(
            self.transactions_for(kind="saving", budget_id=budget.id, **period_kw)
        )
        return income - expenses - savings

    def expenses_by_category(self, year, month):
        totals = {}
        for tx in self.transactions_for(kind="expense", year=year, month=month):
            key = tx.other_label if getattr(tx, "category", None) == "Other" and getattr(tx, "other_label",
                                                                                         None) else tx.category
            totals[key] = totals.get(key, 0) + tx.amount
        return totals
    

from datetime import date
from services.tracker import ExpenseTracker

class BudgetManager:
    def __init__(self, tracker=None):
        self.tracker = tracker if tracker is not None else ExpenseTracker()
        # self.tracker = tracker or ExpenseTracker()
        self._budgets = {}      # {budget.id: budget}, like a primary-key index
        self._goals = {}        # {goal.id: goal}

    def add_budget(self, budget):
        if budget is None:
            raise ValueError("Budget cannot be None.")
        if not budget.id:
            raise ValueError("Budget id is required and cannot be empty.")
        if budget.id in self._budgets:
            raise ValueError(f"Budget with id {budget.id} already exists.")
        self._budgets[budget.id] = budget
        return budget

    def get_budget(self, budget_id):
        if budget_id not in self._budgets:
            raise ValueError("Pot not found.")
        return self._budgets[budget_id]

    def add_goal(self, goal):
        if goal is None:
            raise ValueError("Goal cannot be None.")
        if not goal.id:
            raise ValueError("Goal id is required and cannot be empty.")
        if goal.budget_id not in self._budgets:
            raise ValueError("Budget pot for goal not found.")
        if goal.id in self._goals:
            raise ValueError(f"Goal with id {goal.id} already exists.")
        self._goals[goal.id] = goal
        return goal

    def add_transaction(self, tx):
        if tx is None:
            raise ValueError("Transaction cannot be None.")
        if tx.budget_id not in self._budgets:
            raise ValueError("Budget pot for transaction not found.")

        if tx.kind == "saving":
            if not tx.goal_id or tx.goal_id not in self._goals:
                raise ValueError("Goal for saving transaction not found.")
            goal = self._goals[tx.goal_id]
            if goal.budget_id != tx.budget_id:
                raise ValueError("Goal does not belong to the transaction's budget pot.")
        self.tracker.add(tx)
        return tx

    def remove_budget(self, budget_id):
        budget = self.get_budget(budget_id)  # raises ValueError("Pot not found.") if missing

        has_goal = any(goal.budget_id == budget_id for goal in self._goals.values())
        if has_goal:
            raise ValueError("Cannot remove pot while goals still reference it.")

        has_tx = any(tx.budget_id == budget_id for tx in self.tracker.transactions)
        if has_tx:
            raise ValueError("Cannot remove pot while transactions still reference it.")

        del self._budgets[budget_id]
        return budget

    @property
    def budgets(self):
        return list(self._budgets.values())

    @property
    def goals(self):
        return list(self._goals.values())

    def _to_date(self, value):
        if value is None or isinstance(value, date):
            return value
        return date.fromisoformat(value)

    def pot_summary(self, budget, year, month):
        spent = self.tracker.spent(budget, year, month)
        left_to_spend = self.tracker.left_to_spend(budget, year, month)
        pct = budget.percent_used(spent)

        return {
            "id": budget.id,
            "name": budget.name,
            "period": budget.period.value,
            "limit": budget.limit,
            "spent": spent,
            "remaining": budget.remaining(spent),
            "percent_used": pct,
            "status": budget.status(spent).value,
            "left_to_spend": left_to_spend,
        }

    def goal_summary(self, goal, today):
        ref_date = self._to_date(today)
        saved = self.tracker.saved_for_goal(goal)
        deadline_str = goal.deadline.isoformat() if goal.deadline is not None else None

        return {
            "id": goal.id,
            "name": goal.name,
            "pot_id": goal.budget_id,
            "target": goal.target,
            "saved": saved,
            "remaining": goal.remaining(saved),
            "percent": goal.percent(saved),
            "deadline": deadline_str,
            "months_left": goal.months_left(ref_date),
            "needed_per_month": goal.needed_per_month(saved, ref_date),
            "reached": goal.is_reached(saved),
            "overdue": goal.is_overdue(saved, ref_date),
        }

    def dashboard_summary(self, year, month, today):
        return {
            "month": f"{year:04d}-{month:02d}",
            "totals": {
                "income": self.tracker.total_income(year, month),
                "expenses": self.tracker.total_expenses(year, month),
                "savings": self.tracker.total_savings(year, month),
                "left": self.tracker.balance(year, month),
            },
            "pots": [self.pot_summary(b, year, month) for b in self.budgets],
            "goals": [self.goal_summary(g, today) for g in self.goals],
        }

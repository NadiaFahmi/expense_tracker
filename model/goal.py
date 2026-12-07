
from model.entity import Entity
from datetime import date
from model.money import to_money
import math

class SavingsGoal(Entity):
    def __init__(self,name, target, budget_id, deadline=None):
        super().__init__()
        self.name = name
        self.target = target
        self.budget_id = budget_id
        self.deadline = deadline

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = self.clean_name(value, "Goal name")

    @property
    def target(self):
        return self._target

    @target.setter
    def target(self, value):
        money_value = to_money(value)
        if money_value <= 0:
            raise ValueError("Target must be positive.")
        self._target = money_value


    @property
    def budget_id(self):
        return self._budget_id

    @budget_id.setter
    def budget_id(self, value):
        if not value or not str(value).strip():
            raise ValueError("budget_id is required and cannot be empty.")
        self._budget_id = str(value).strip()

    @property
    def deadline(self):
        if self._deadline is None:
            return None
        return  date.fromisoformat(self._deadline)

    @deadline.setter
    def deadline(self, value):
        if value is None:
            self._deadline = None
            return
        if isinstance(value, date):
            value = value.isoformat()  # a date becomes "2027-06-30"
        if not isinstance(value, str):
            raise ValueError("Deadline must be in YYYY-MM-DD format.")
        try:
            date.fromisoformat(value)
        except ValueError:
            raise ValueError("Deadline must be in YYYY-MM-DD format.") from None
        self._deadline = value

    def remaining(self, saved):
        return max(0, self.target - saved)

    def percent(self, saved):
        return min(100, round(saved / self.target * 100))

    def is_reached(self, saved):
        return saved >= self.target

    def months_left(self, today):
        deadline = self.deadline
        if deadline is None:
            return None

        months =(deadline.year - today.year) * 12 + (
                deadline.month - today.month
        )
        return max(0,months)

    def needed_per_month(self, saved, today):
        if self.deadline is None:
            return None
        if self.is_reached(saved):
            return 0
        rem = self.remaining(saved)
        months = self.months_left(today)
        if months == 0:
            return rem
        return math.ceil(rem / months)

    def is_overdue(self, saved, today):
        if self.deadline is None:
            return False
        return today > self.deadline and not self.is_reached(saved)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "target": str(self.target),
            "budget_id": self.budget_id,
            "deadline": self._deadline,
        }

    @classmethod
    def from_dict(cls, data):
        goal = cls(
            name=data["name"],
            target=data["target"],
            budget_id=data["budget_id"],
            deadline=data.get("deadline"),
        )
        if "id" in data:
            goal.id = data["id"]
        return goal

    def __repr__(self):
        return (
            f"SavingsGoal(name={self.name!r}, target={self.target!r}, "
            f"budget_id={self.budget_id!r}, deadline={self._deadline!r})"
        )






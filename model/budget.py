from enum import StrEnum
from decimal import Decimal
from model.entity import Entity
from model.money import to_money

class Period(StrEnum):
    MONTHLY = "monthly"
    TOTAL = "total"

class Status(StrEnum):
    OK = "ok"
    WARNING = "warning"
    OVER = "over"


class Budget(Entity):
    WARNING_AT = Decimal("0.8")

    def __init__(self, name, limit=None, period=Period.MONTHLY):
        super().__init__()
        self.name = name
        self.period = period
        self.limit = limit

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = self.clean_name(value, "Budget name")

    @property
    def limit(self):
        return self._limit

    @limit.setter
    def limit(self, value):
        if value is None:
            self._limit = None
            return
        money_value = to_money(value)
        if money_value <= 0:
            raise ValueError("Limit must be positive.")
        self._limit = money_value

    @property
    def has_limit(self):
        return self.limit is not None

    @property
    def period(self):
        return self._period

    @period.setter
    def period(self, value):
        self._period = Period(value)

    def _spent_money(self, spent):
        if not self.has_limit:
            return None
        return to_money(spent)

    def remaining(self, spent):
        spent_amount = self._spent_money(spent)
        if spent_amount is None:
            return None
        return self.limit - spent_amount

    def percent_used(self, spent):
        spent_amount = self._spent_money(spent)
        if spent_amount is None:
            return None
        return round((spent_amount / self.limit) * 100)

    def status(self, spent):
        spent_amount = self._spent_money(spent)
        if spent_amount is None:
            return Status.OK
        ratio  = spent_amount / self.limit
        if ratio  < self.WARNING_AT:
            return Status.OK
        if ratio  <= Decimal("1"):
            return Status.WARNING
        return Status.OVER


    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "limit": str(self.limit) if self.limit is not None else None,
            "period": self.period.value,
        }

    @classmethod
    def from_dict(cls, data):
        b = cls(
            name=data["name"],
            limit=data.get("limit"),
            period=data.get("period", Period.MONTHLY),
        )
        if "id" in data:
            b.id = data["id"]
        return b


    def __repr__(self):
        return f"Budget({self.name!r}, limit={self.limit!r}, period={self.period.value})"
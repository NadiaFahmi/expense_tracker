from enum import StrEnum
import uuid

class Period(StrEnum):
    MONTHLY = "monthly"
    TOTAL = "total"

class Status(StrEnum):
    OK = "ok"
    WARNING = "warning"
    OVER = "over"


class Budget:
    WARNING_AT = 0.8

    def __init__(self, name, limit=None, period=Period.MONTHLY):
        self.id = uuid.uuid4().hex
        self.name = name
        self.period = Period(period)
        self.limit = limit

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        cleaned = value.strip() if isinstance(value, str) else ""
        if not cleaned:
            raise ValueError("Budget name cannot be empty.")
        self._name = cleaned

    @property
    def limit(self):
        return self._limit

    @limit.setter
    def limit(self, value):
        if value is not None and value <= 0:
            raise ValueError("Limit must be positive.")
        self._limit = value

    @property
    def has_limit(self):
        return self.limit is not None

    @property
    def period(self):
        return self._period

    @period.setter
    def period(self, value):
        self._period = Period(value)


    def remaining(self, spent):
        if not self.has_limit:
            return None
        return self.limit - spent

    def percent_used(self, spent):
        if not self.has_limit:
            return None
        return round((spent / self.limit) * 100)

    def status(self, spent):
        if not self.has_limit:
            return Status.OK
        ratio  = spent / self.limit
        if ratio  < self.WARNING_AT:
            return Status.OK
        if ratio  <= 1:
            return Status.WARNING
        return Status.OVER


    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "limit": self.limit,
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

    def __eq__(self, other):
        if not isinstance(other, Budget):
            return NotImplemented
        return self.id == other.id

    def __hash__(self):
        return hash(self.id)

    def __repr__(self):
        return f"Budget({self.name!r}, limit={self.limit!r}, period={self.period.value})"
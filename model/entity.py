
import uuid


class Entity:
    """Base class for anything with a unique id."""

    def __init__(self):
        self.id = uuid.uuid4().hex

    def __eq__(self, other):
        if not isinstance(other, type(self)):
            return NotImplemented
        return self.id == other.id

    def __hash__(self):
        return hash(self.id)

    @staticmethod
    def clean_name(value, what="Name"):
        """Return value stripped, or raise if it's empty or not text."""
        cleaned = value.strip() if isinstance(value, str) else ""
        if not cleaned:
            raise ValueError(f"{what} cannot be empty.")
        return cleaned
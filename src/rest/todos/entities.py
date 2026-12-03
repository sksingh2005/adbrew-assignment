"""Domain objects for the todos feature, independent of storage and HTTP."""
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict


@dataclass(frozen=True)
class NewTodo:
    """A validated todo that has not been persisted yet (no id)."""

    description: str
    created_at: datetime


@dataclass(frozen=True)
class Todo:
    """A persisted todo item."""

    id: str
    description: str
    created_at: datetime

    def to_dict(self) -> Dict[str, Any]:
        """JSON-friendly representation used by the API."""
        return {
            "id": self.id,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
        }

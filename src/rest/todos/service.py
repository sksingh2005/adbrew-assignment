"""Business logic for todos."""
from datetime import datetime, timezone
from typing import Any, Callable, List

from .entities import NewTodo, Todo
from .repository import TodoRepository
from .validators import validate_description

Clock = Callable[[], datetime]


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class TodoService:
    """Use cases for todos. Storage and time are injected for testability."""

    def __init__(self, repository: TodoRepository, clock: Clock = utc_now):
        self._repository = repository
        self._clock = clock

    def list_todos(self) -> List[Todo]:
        return self._repository.list_all()

    def create_todo(self, description: Any) -> Todo:
        new_todo = NewTodo(
            description=validate_description(description),
            created_at=self._timestamp(),
        )
        return self._repository.add(new_todo)

    def _timestamp(self) -> datetime:
        # MongoDB stores datetimes with millisecond precision; truncating up
        # front keeps the value returned on create identical to later reads.
        now = self._clock()
        return now.replace(microsecond=now.microsecond // 1000 * 1000)

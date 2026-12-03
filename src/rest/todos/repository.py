"""Persistence for todos.

`TodoRepository` is the abstraction the service depends on;
`MongoTodoRepository` is the MongoDB implementation. Swapping storage (or
using an in-memory fake in tests) only requires another implementation.
"""
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List

from pymongo import DESCENDING
from pymongo.collection import Collection
from pymongo.errors import PyMongoError

from .entities import NewTodo, Todo
from .exceptions import TodoStorageError

logger = logging.getLogger(__name__)


class TodoRepository(ABC):
    @abstractmethod
    def list_all(self) -> List[Todo]:
        """Return all todos, newest first."""

    @abstractmethod
    def add(self, todo: NewTodo) -> Todo:
        """Persist a new todo and return it with its assigned id."""


class MongoTodoRepository(TodoRepository):
    def __init__(self, collection: Collection):
        self._collection = collection

    def list_all(self) -> List[Todo]:
        try:
            # _id breaks ties between todos created in the same instant.
            cursor = self._collection.find().sort(
                [("created_at", DESCENDING), ("_id", DESCENDING)]
            )
            return [self._to_entity(document) for document in cursor]
        except PyMongoError as exc:
            logger.exception("Failed to list todos")
            raise TodoStorageError("Could not load todos.") from exc

    def add(self, todo: NewTodo) -> Todo:
        document = {"description": todo.description, "created_at": todo.created_at}
        try:
            result = self._collection.insert_one(document)
        except PyMongoError as exc:
            logger.exception("Failed to insert todo")
            raise TodoStorageError("Could not save the todo.") from exc
        return Todo(
            id=str(result.inserted_id),
            description=todo.description,
            created_at=todo.created_at,
        )

    @staticmethod
    def _to_entity(document: Dict[str, Any]) -> Todo:
        return Todo(
            id=str(document["_id"]),
            description=document["description"],
            created_at=document["created_at"],
        )

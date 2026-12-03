"""Composition root: wires concrete implementations into the service.

Keeping construction here means views and the service never instantiate
their own dependencies, so either can be tested with substitutes.
"""
from rest.mongo import get_database

from .repository import MongoTodoRepository
from .service import TodoService

TODOS_COLLECTION = "todos"


def get_todo_service() -> TodoService:
    collection = get_database()[TODOS_COLLECTION]
    return TodoService(MongoTodoRepository(collection))

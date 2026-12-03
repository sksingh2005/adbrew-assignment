"""Test doubles implementing the TodoRepository interface."""
from typing import List

from todos.entities import NewTodo, Todo
from todos.exceptions import TodoStorageError
from todos.repository import TodoRepository


class InMemoryTodoRepository(TodoRepository):
    def __init__(self):
        self.todos: List[Todo] = []

    def list_all(self) -> List[Todo]:
        return sorted(self.todos, key=lambda todo: todo.created_at, reverse=True)

    def add(self, todo: NewTodo) -> Todo:
        saved = Todo(
            id=str(len(self.todos) + 1),
            description=todo.description,
            created_at=todo.created_at,
        )
        self.todos.append(saved)
        return saved


class UnavailableTodoRepository(TodoRepository):
    """Simulates the database being unreachable."""

    def list_all(self) -> List[Todo]:
        raise TodoStorageError("Could not load todos.")

    def add(self, todo: NewTodo) -> Todo:
        raise TodoStorageError("Could not save the todo.")

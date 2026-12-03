from datetime import datetime, timedelta, timezone

from django.test import SimpleTestCase

from todos.exceptions import TodoValidationError
from todos.service import TodoService

from .fakes import InMemoryTodoRepository

FIXED_NOW = datetime(2026, 12, 4, 10, 30, 15, 123456, tzinfo=timezone.utc)


class TodoServiceTests(SimpleTestCase):
    def setUp(self):
        self.repository = InMemoryTodoRepository()
        self.service = TodoService(self.repository, clock=lambda: FIXED_NOW)

    def test_create_todo_persists_cleaned_description(self):
        todo = self.service.create_todo("  Learn React  ")

        self.assertEqual(todo.description, "Learn React")
        self.assertEqual(self.repository.todos, [todo])

    def test_create_todo_truncates_timestamp_to_milliseconds(self):
        # Matches MongoDB's datetime precision so create/read values agree.
        todo = self.service.create_todo("Learn Mongo")

        self.assertEqual(todo.created_at, FIXED_NOW.replace(microsecond=123000))

    def test_invalid_todo_is_not_persisted(self):
        with self.assertRaises(TodoValidationError):
            self.service.create_todo("   ")

        self.assertEqual(self.repository.todos, [])

    def test_list_todos_returns_newest_first(self):
        times = iter([FIXED_NOW, FIXED_NOW + timedelta(minutes=1)])
        service = TodoService(self.repository, clock=lambda: next(times))
        older = service.create_todo("first")
        newer = service.create_todo("second")

        self.assertEqual(service.list_todos(), [newer, older])

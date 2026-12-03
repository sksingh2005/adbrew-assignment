from datetime import datetime, timezone

from django.test import SimpleTestCase
from django.urls import resolve
from rest_framework import status
from rest_framework.test import APIRequestFactory

from rest.views import TodoListView
from todos.service import TodoService

from .fakes import InMemoryTodoRepository, UnavailableTodoRepository

FIXED_NOW = datetime(2026, 12, 4, 10, 30, tzinfo=timezone.utc)


class TodoListViewTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.repository = InMemoryTodoRepository()
        self.view = self._view_for(self.repository)

    @staticmethod
    def _view_for(repository):
        service = TodoService(repository, clock=lambda: FIXED_NOW)
        return TodoListView.as_view(service_factory=lambda: service)

    def _post(self, data, view=None, **kwargs):
        request = self.factory.post("/todos", data, format="json", **kwargs)
        return (view or self.view)(request)

    def _get(self, view=None):
        return (view or self.view)(self.factory.get("/todos"))

    def test_get_returns_empty_list(self):
        response = self._get()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"todos": []})

    def test_post_creates_todo_and_get_lists_it(self):
        response = self._post({"description": "Learn Docker"})

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        expected = {
            "id": "1",
            "description": "Learn Docker",
            "created_at": "2026-12-04T10:30:00+00:00",
        }
        self.assertEqual(response.data, expected)
        self.assertEqual(self._get().data, {"todos": [expected]})

    def test_post_with_invalid_description_returns_400(self):
        response = self._post({"description": "   "})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"]["code"], "validation_error")
        self.assertEqual(self.repository.todos, [])

    def test_post_with_non_object_body_returns_400(self):
        response = self._post(["Learn Docker"])

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"]["code"], "validation_error")

    def test_post_with_malformed_json_returns_400_in_standard_shape(self):
        request = self.factory.post("/todos", "{not json", content_type="application/json")
        response = self.view(request)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"]["code"], "parse_error")

    def test_storage_failure_returns_503(self):
        view = self._view_for(UnavailableTodoRepository())

        responses = {"GET": self._get(view), "POST": self._post({"description": "x"}, view)}
        for method, response in responses.items():
            with self.subTest(method=method):
                self.assertEqual(response.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)
                self.assertEqual(response.data["error"]["code"], "storage_unavailable")


class TodoUrlTests(SimpleTestCase):
    def test_route_works_with_and_without_trailing_slash(self):
        for path in ("/todos", "/todos/"):
            with self.subTest(path=path):
                self.assertEqual(resolve(path).func.view_class, TodoListView)

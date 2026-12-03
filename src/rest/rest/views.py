"""HTTP layer: translate requests/responses and delegate to the todo service.

Domain errors are not handled here; they propagate to the DRF exception
handler (see `todos.exception_handler`), which maps them to HTTP responses.
"""
from collections.abc import Mapping
from typing import Callable

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from todos.dependencies import get_todo_service
from todos.exceptions import TodoValidationError
from todos.service import TodoService


class TodoListView(APIView):
    # Overridable via `TodoListView.as_view(service_factory=...)`, e.g. in tests.
    service_factory: Callable[[], TodoService] = staticmethod(get_todo_service)

    def get(self, request: Request) -> Response:
        todos = self.service_factory().list_todos()
        return Response({"todos": [todo.to_dict() for todo in todos]})

    def post(self, request: Request) -> Response:
        if not isinstance(request.data, Mapping):
            raise TodoValidationError("Request body must be a JSON object.")

        todo = self.service_factory().create_todo(request.data.get("description"))
        return Response(todo.to_dict(), status=status.HTTP_201_CREATED)

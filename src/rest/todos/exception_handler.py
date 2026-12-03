"""DRF exception handler producing one consistent error shape:

    {"error": {"code": "<machine_readable>", "message": "<human readable>"}}

Domain errors are mapped to status codes here, so views stay free of
try/except boilerplate and every endpoint reports errors the same way.
"""
from typing import Any, Dict, Optional

from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from .exceptions import TodoError, TodoStorageError, TodoValidationError

STATUS_BY_ERROR = {
    TodoValidationError: status.HTTP_400_BAD_REQUEST,
    TodoStorageError: status.HTTP_503_SERVICE_UNAVAILABLE,
}


def error_body(code: str, message: str) -> Dict[str, Any]:
    return {"error": {"code": code, "message": message}}


def api_exception_handler(exc: Exception, context: Dict[str, Any]) -> Optional[Response]:
    if isinstance(exc, TodoError):
        http_status = STATUS_BY_ERROR.get(type(exc), status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response(error_body(exc.code, str(exc)), status=http_status)

    # DRF's own errors (malformed JSON, unsupported method, ...): keep DRF's
    # status code and headers, but reshape the body to match.
    response = drf_exception_handler(exc, context)
    if response is not None and isinstance(exc, APIException):
        response.data = error_body(exc.default_code, str(exc.detail))
    # None -> unexpected error: Django returns a 500 and logs the traceback.
    return response

"""Domain errors raised by the todos feature.

Callers (e.g. the HTTP layer) depend on these types rather than on
storage-specific exceptions such as pymongo's, keeping layers decoupled.
"""


class TodoError(Exception):
    """Base class for all todo domain errors."""

    code = "todo_error"


class TodoValidationError(TodoError):
    """Client-supplied data is invalid."""

    code = "validation_error"


class TodoStorageError(TodoError):
    """The underlying storage could not complete the operation."""

    code = "storage_unavailable"

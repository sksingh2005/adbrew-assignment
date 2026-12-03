"""Input validation rules for todos."""
from typing import Any

from .exceptions import TodoValidationError

DESCRIPTION_MAX_LENGTH = 500


def validate_description(value: Any) -> str:
    """Return the cleaned description, or raise TodoValidationError.

    Leading/trailing whitespace is stripped before checking, so a
    whitespace-only description counts as empty.
    """
    if not isinstance(value, str):
        raise TodoValidationError("'description' must be a string.")

    description = value.strip()
    if not description:
        raise TodoValidationError("'description' must not be empty.")
    if len(description) > DESCRIPTION_MAX_LENGTH:
        raise TodoValidationError(
            f"'description' must be at most {DESCRIPTION_MAX_LENGTH} characters."
        )
    return description

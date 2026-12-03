from django.test import SimpleTestCase

from todos.exceptions import TodoValidationError
from todos.validators import DESCRIPTION_MAX_LENGTH, validate_description


class ValidateDescriptionTests(SimpleTestCase):
    def test_returns_stripped_description(self):
        self.assertEqual(validate_description("  Learn Docker \n"), "Learn Docker")

    def test_accepts_description_at_max_length(self):
        description = "x" * DESCRIPTION_MAX_LENGTH
        self.assertEqual(validate_description(description), description)

    def test_rejects_invalid_values(self):
        invalid_values = {
            "missing": None,
            "not a string": 42,
            "empty": "",
            "whitespace only": "   ",
            "too long": "x" * (DESCRIPTION_MAX_LENGTH + 1),
        }
        for case, value in invalid_values.items():
            with self.subTest(case):
                with self.assertRaises(TodoValidationError):
                    validate_description(value)

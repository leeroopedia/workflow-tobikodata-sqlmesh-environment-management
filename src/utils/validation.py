"""
Input validation helpers for environment management operations.

Validates environment names, date ranges, and other user inputs
before passing them to SQLMesh APIs.
"""

import re
import typing as t
from datetime import datetime


VALID_ENV_NAME_PATTERN = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*$")
RESERVED_ENVIRONMENTS = {"prod", "production"}


def validate_environment_name(name: str) -> str:
    """Validate and sanitize an environment name.

    Environment names must be valid SQL identifiers: start with a letter
    or underscore, contain only alphanumeric characters and underscores.

    Args:
        name: The environment name to validate.

    Returns:
        The sanitized (lowercased) environment name.

    Raises:
        ValueError: If the name is empty or contains invalid characters.
    """
    if not name or not name.strip():
        raise ValueError("Environment name cannot be empty.")

    sanitized = name.strip().lower()

    if not VALID_ENV_NAME_PATTERN.match(sanitized):
        raise ValueError(
            f"Invalid environment name '{name}'. "
            "Names must start with a letter or underscore and contain "
            "only alphanumeric characters and underscores."
        )

    return sanitized


def validate_not_production(name: str) -> str:
    """Validate that the environment name is not a production environment.

    Args:
        name: The environment name to check.

    Returns:
        The validated environment name.

    Raises:
        ValueError: If the name refers to a production environment.
    """
    sanitized = validate_environment_name(name)
    if sanitized in RESERVED_ENVIRONMENTS:
        raise ValueError(
            f"Cannot perform this operation on production environment '{name}'."
        )
    return sanitized


def validate_date(date_str: t.Optional[str]) -> t.Optional[str]:
    """Validate a date string in common formats.

    Accepts ISO 8601 dates (YYYY-MM-DD) and datetime strings.

    Args:
        date_str: Optional date string to validate.

    Returns:
        The validated date string, or None if input is None.

    Raises:
        ValueError: If the date string is not a valid format.
    """
    if date_str is None:
        return None

    formats = ["%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"]

    for fmt in formats:
        try:
            datetime.strptime(date_str, fmt)
            return date_str
        except ValueError:
            continue

    raise ValueError(
        f"Invalid date format '{date_str}'. "
        "Expected YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS."
    )


def validate_model_selection(
    models: t.Optional[t.Collection[str]],
) -> t.Optional[t.Collection[str]]:
    """Validate model name patterns.

    Args:
        models: Optional collection of model name patterns.

    Returns:
        The validated collection, or None if input is None.

    Raises:
        ValueError: If any model name is empty.
    """
    if models is None:
        return None

    validated = []
    for model in models:
        if not model or not model.strip():
            raise ValueError("Model name cannot be empty.")
        validated.append(model.strip())

    return validated

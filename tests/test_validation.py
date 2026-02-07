"""Unit tests for input validation helpers."""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.utils.validation import (
    validate_environment_name,
    validate_not_production,
    validate_date,
    validate_model_selection,
)


class TestValidateEnvironmentName:
    """Tests for validate_environment_name."""

    def test_valid_simple_name(self) -> None:
        assert validate_environment_name("dev") == "dev"

    def test_valid_underscore_name(self) -> None:
        assert validate_environment_name("dev__feature_branch") == "dev__feature_branch"

    def test_valid_name_with_numbers(self) -> None:
        assert validate_environment_name("staging2") == "staging2"

    def test_leading_underscore(self) -> None:
        assert validate_environment_name("_temp") == "_temp"

    def test_uppercase_is_lowered(self) -> None:
        assert validate_environment_name("DEV") == "dev"

    def test_mixed_case_is_lowered(self) -> None:
        assert validate_environment_name("Dev_Branch") == "dev_branch"

    def test_strips_whitespace(self) -> None:
        assert validate_environment_name("  dev  ") == "dev"

    def test_empty_string_raises(self) -> None:
        with pytest.raises(ValueError, match="cannot be empty"):
            validate_environment_name("")

    def test_whitespace_only_raises(self) -> None:
        with pytest.raises(ValueError, match="cannot be empty"):
            validate_environment_name("   ")

    def test_starts_with_number_raises(self) -> None:
        with pytest.raises(ValueError, match="Invalid environment name"):
            validate_environment_name("1dev")

    def test_contains_hyphen_raises(self) -> None:
        with pytest.raises(ValueError, match="Invalid environment name"):
            validate_environment_name("dev-branch")

    def test_contains_dot_raises(self) -> None:
        with pytest.raises(ValueError, match="Invalid environment name"):
            validate_environment_name("dev.branch")

    def test_contains_space_raises(self) -> None:
        with pytest.raises(ValueError, match="Invalid environment name"):
            validate_environment_name("dev branch")


class TestValidateNotProduction:
    """Tests for validate_not_production."""

    def test_dev_is_allowed(self) -> None:
        assert validate_not_production("dev") == "dev"

    def test_prod_raises(self) -> None:
        with pytest.raises(ValueError, match="production environment"):
            validate_not_production("prod")

    def test_production_raises(self) -> None:
        with pytest.raises(ValueError, match="production environment"):
            validate_not_production("production")

    def test_prod_case_insensitive(self) -> None:
        with pytest.raises(ValueError, match="production environment"):
            validate_not_production("PROD")


class TestValidateDate:
    """Tests for validate_date."""

    def test_none_returns_none(self) -> None:
        assert validate_date(None) is None

    def test_valid_date(self) -> None:
        assert validate_date("2024-01-15") == "2024-01-15"

    def test_valid_datetime(self) -> None:
        assert validate_date("2024-01-15T10:30:00") == "2024-01-15T10:30:00"

    def test_valid_datetime_with_space(self) -> None:
        assert validate_date("2024-01-15 10:30:00") == "2024-01-15 10:30:00"

    def test_invalid_format_raises(self) -> None:
        with pytest.raises(ValueError, match="Invalid date format"):
            validate_date("01/15/2024")

    def test_garbage_raises(self) -> None:
        with pytest.raises(ValueError, match="Invalid date format"):
            validate_date("not-a-date")


class TestValidateModelSelection:
    """Tests for validate_model_selection."""

    def test_none_returns_none(self) -> None:
        assert validate_model_selection(None) is None

    def test_valid_models(self) -> None:
        result = validate_model_selection(["model_a", "model_b"])
        assert result == ["model_a", "model_b"]

    def test_strips_whitespace(self) -> None:
        result = validate_model_selection(["  model_a  "])
        assert result == ["model_a"]

    def test_empty_model_raises(self) -> None:
        with pytest.raises(ValueError, match="Model name cannot be empty"):
            validate_model_selection(["model_a", ""])

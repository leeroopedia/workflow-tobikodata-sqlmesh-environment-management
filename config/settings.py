"""
Configuration settings for the environment management workflow.

Manages project paths, default parameters, and environment-specific
settings used across all workflow steps.
"""

import typing as t
from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass
class WorkflowConfig:
    """Configuration for the environment management workflow.

    Attributes:
        project_path: Path to the SQLMesh project root.
        gateway: Optional gateway name for multi-warehouse setups.
        default_environment: Default environment name for operations.
        create_from: Base environment to clone when creating new environments.
        ttl: Time-to-live for development environments (e.g., "24h", "7d").
        table_diff_limit: Maximum rows to display in table diff samples.
        table_diff_decimals: Decimal precision for float comparisons.
        auto_apply: Whether to auto-apply plans without confirmation.
        skip_tests: Whether to skip unit tests during plan creation.
        select_models: Optional list of model name patterns to filter operations.
    """

    project_path: str = "."
    gateway: t.Optional[str] = None
    default_environment: str = "dev"
    create_from: str = "prod"
    ttl: t.Optional[str] = None
    table_diff_limit: int = 20
    table_diff_decimals: int = 3
    auto_apply: bool = False
    skip_tests: bool = False
    select_models: t.Optional[t.List[str]] = None

    @classmethod
    def from_yaml(cls, path: t.Union[str, Path]) -> "WorkflowConfig":
        """Load configuration from a YAML file.

        Args:
            path: Path to the YAML configuration file.

        Returns:
            WorkflowConfig populated from the file.

        Raises:
            FileNotFoundError: If the config file does not exist.
            yaml.YAMLError: If the file is not valid YAML.
        """
        config_path = Path(path)
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        with open(config_path) as f:
            data = yaml.safe_load(f) or {}

        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})

    def to_dict(self) -> t.Dict[str, t.Any]:
        """Serialize configuration to a dictionary.

        Returns:
            Dictionary representation of the configuration.
        """
        from dataclasses import asdict
        return asdict(self)

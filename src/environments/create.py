"""
Step 1: Environment Creation

Creates new virtual data environments in SQLMesh. Virtual environments are
lightweight branches of the data warehouse that share unchanged physical data
with their base environment while isolating modifications.

Key SQLMesh APIs:
    - Context.plan(environment=..., create_from=...)
    - Context.apply(plan)
"""

import logging
import typing as t

from sqlmesh.core.context import Context
from sqlmesh.core.plan import Plan

from config.settings import WorkflowConfig

logger = logging.getLogger(__name__)


def create_environment(
    context: Context,
    environment: str,
    *,
    create_from: t.Optional[str] = None,
    start: t.Optional[str] = None,
    end: t.Optional[str] = None,
    skip_tests: bool = False,
    skip_backfill: bool = False,
    no_prompts: bool = False,
    auto_apply: bool = False,
    select_models: t.Optional[t.Collection[str]] = None,
    forward_only: bool = False,
) -> Plan:
    """Create a new virtual data environment.

    Creates a plan targeting the specified environment name. When applied,
    SQLMesh creates the environment namespace in the warehouse and establishes
    view references to existing physical data for unchanged models. Only models
    that differ from the base environment are physically materialized.

    Args:
        context: Initialized SQLMesh Context.
        environment: Name of the environment to create (e.g., "dev", "staging").
        create_from: Base environment to clone from. Defaults to "prod".
        start: Optional start date for backfill range.
        end: Optional end date for backfill range.
        skip_tests: Skip unit test execution during plan creation.
        skip_backfill: Skip data backfill (create views only).
        no_prompts: Disable interactive prompts.
        auto_apply: Automatically apply the plan without confirmation.
        select_models: Optional collection of model names to include.
        forward_only: Prevent breaking changes to downstream models.

    Returns:
        The created Plan object.

    Raises:
        sqlmesh.utils.errors.PlanError: If plan creation fails.

    Example:
        >>> from sqlmesh.core.context import Context
        >>> ctx = Context(paths="path/to/project")
        >>> plan = create_environment(ctx, "dev__feature_branch")
    """
    logger.info(
        "Creating environment '%s' from '%s'",
        environment,
        create_from or "prod",
    )

    plan = context.plan(
        environment=environment,
        create_from=create_from,
        start=start,
        end=end,
        skip_tests=skip_tests,
        skip_backfill=skip_backfill,
        no_prompts=no_prompts,
        auto_apply=auto_apply,
        select_models=select_models,
        forward_only=forward_only,
    )

    logger.info(
        "Plan created for environment '%s': %d model changes detected",
        environment,
        len(plan.directly_modified) if hasattr(plan, "directly_modified") else 0,
    )

    return plan


def create_and_apply_environment(
    context: Context,
    environment: str,
    *,
    config: t.Optional[WorkflowConfig] = None,
) -> None:
    """Create and apply an environment in a single operation.

    Convenience function that creates a plan and immediately applies it,
    using configuration defaults.

    Args:
        context: Initialized SQLMesh Context.
        environment: Name of the environment to create.
        config: Optional workflow configuration for defaults.
    """
    cfg = config or WorkflowConfig()

    plan = create_environment(
        context,
        environment,
        create_from=cfg.create_from,
        skip_tests=cfg.skip_tests,
        no_prompts=True,
        auto_apply=False,
        select_models=cfg.select_models,
    )

    logger.info("Applying plan for environment '%s'...", environment)
    context.apply(plan)
    logger.info("Environment '%s' created successfully.", environment)

"""
Step 4: Environment Promotion

Promotes changes from a development environment to production. The plan
compares the dev environment's model versions against production and generates
the necessary backfill operations for a safe deployment.

Key SQLMesh APIs:
    - Context.plan(environment=None)  # targeting prod
    - Context.apply(plan)
"""

import logging
import typing as t

from sqlmesh.core.context import Context
from sqlmesh.core.plan import Plan

logger = logging.getLogger(__name__)


def promote_to_production(
    context: Context,
    *,
    start: t.Optional[str] = None,
    end: t.Optional[str] = None,
    no_gaps: bool = True,
    skip_tests: bool = False,
    no_prompts: bool = False,
    auto_apply: bool = False,
    select_models: t.Optional[t.Collection[str]] = None,
    restate_models: t.Optional[t.Iterable[str]] = None,
) -> Plan:
    """Create a production promotion plan.

    Generates a plan that targets the production environment (environment=None
    or "prod"). Compares current model definitions against the production state
    and determines required backfills.

    Args:
        context: Initialized SQLMesh Context.
        start: Optional start date for backfill range.
        end: Optional end date for backfill range.
        no_gaps: Ensure no data gaps exist (default True).
        skip_tests: Skip unit tests during plan creation.
        no_prompts: Disable interactive prompts.
        auto_apply: Automatically apply without confirmation.
        select_models: Optional model name filter.
        restate_models: Models to force restatement.

    Returns:
        Plan targeting the production environment.

    Example:
        >>> ctx = Context(paths="path/to/project")
        >>> plan = promote_to_production(ctx, no_prompts=True)
        >>> ctx.apply(plan)
    """
    logger.info("Creating production promotion plan...")

    plan = context.plan(
        environment=None,  # None targets production
        start=start,
        end=end,
        no_gaps=no_gaps,
        skip_tests=skip_tests,
        no_prompts=no_prompts,
        auto_apply=auto_apply,
        select_models=select_models,
        restate_models=restate_models,
    )

    logger.info("Production plan created successfully.")
    return plan


def promote_and_apply(
    context: Context,
    *,
    start: t.Optional[str] = None,
    end: t.Optional[str] = None,
    no_gaps: bool = True,
    skip_tests: bool = False,
    select_models: t.Optional[t.Collection[str]] = None,
) -> None:
    """Promote changes to production and apply immediately.

    Convenience function that creates a production plan and applies it
    in a single operation. Uses no_prompts=True for non-interactive execution.

    Args:
        context: Initialized SQLMesh Context.
        start: Optional start date for backfill.
        end: Optional end date for backfill.
        no_gaps: Ensure no data gaps (default True).
        skip_tests: Skip unit tests.
        select_models: Optional model name filter.
    """
    plan = promote_to_production(
        context,
        start=start,
        end=end,
        no_gaps=no_gaps,
        skip_tests=skip_tests,
        no_prompts=True,
        auto_apply=False,
        select_models=select_models,
    )

    logger.info("Applying production plan...")
    context.apply(plan)
    logger.info("Production promotion complete.")

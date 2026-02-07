"""
Step 2: Environment Listing and Inspection

Lists all active environments with their metadata and inspects individual
environments to see which models are materialized, shared with production,
and the current state of the virtual layer.

Key SQLMesh APIs:
    - StateReader.get_environments()
    - StateReader.get_environment(name)
    - StateReader.get_environments_summary()
"""

import logging
import typing as t
from datetime import datetime

from sqlmesh.core.context import Context
from sqlmesh.core.environment import Environment, EnvironmentSummary

logger = logging.getLogger(__name__)


def list_environments(context: Context) -> t.List[EnvironmentSummary]:
    """List all active environments with summary information.

    Retrieves lightweight summaries of all environments including their
    names, creation dates, expiration times, and finalization status.

    Args:
        context: Initialized SQLMesh Context.

    Returns:
        List of EnvironmentSummary objects sorted by name.

    Example:
        >>> ctx = Context(paths="path/to/project")
        >>> summaries = list_environments(ctx)
        >>> for env in summaries:
        ...     print(f"{env.name}: expires={env.expiration_ts}")
    """
    logger.info("Fetching environment list...")
    summaries = context.state_sync.get_environments_summary()
    logger.info("Found %d environments.", len(summaries))
    return sorted(summaries, key=lambda e: e.name)


def inspect_environment(
    context: Context,
    environment: str,
) -> t.Optional[Environment]:
    """Inspect a single environment in detail.

    Retrieves full environment details including snapshot references,
    promoted snapshot IDs, and finalization state.

    Args:
        context: Initialized SQLMesh Context.
        environment: Name of the environment to inspect.

    Returns:
        Environment object if found, None otherwise.

    Example:
        >>> ctx = Context(paths="path/to/project")
        >>> env = inspect_environment(ctx, "dev")
        >>> if env:
        ...     print(f"Snapshots: {len(env.snapshots)}")
        ...     print(f"Promoted: {len(env.promoted_snapshots)}")
    """
    logger.info("Inspecting environment '%s'...", environment)
    env = context.state_sync.get_environment(environment)
    if env is None:
        logger.warning("Environment '%s' not found.", environment)
    else:
        logger.info(
            "Environment '%s': %d snapshots, finalized=%s, expired=%s",
            env.name,
            len(env.snapshots),
            env.finalized_ts is not None,
            env.expired,
        )
    return env


def get_environment_details(
    context: Context,
    environment: str,
) -> t.Dict[str, t.Any]:
    """Get a structured dictionary of environment details.

    Provides a human-readable summary of the environment state,
    suitable for display or serialization.

    Args:
        context: Initialized SQLMesh Context.
        environment: Name of the environment to describe.

    Returns:
        Dictionary with environment metadata and statistics.
    """
    env = inspect_environment(context, environment)
    if env is None:
        return {"name": environment, "exists": False}

    return {
        "name": env.name,
        "exists": True,
        "is_production": not env.naming_info.is_dev,
        "snapshot_count": len(env.snapshots),
        "promoted_count": len(env.promoted_snapshots),
        "start_at": str(env.start_at) if env.start_at else None,
        "end_at": str(env.end_at) if env.end_at else None,
        "plan_id": env.plan_id,
        "finalized": env.finalized_ts is not None,
        "finalized_ts": str(env.finalized_ts) if env.finalized_ts else None,
        "expired": env.expired,
        "expiration_ts": str(env.expiration_ts) if env.expiration_ts else None,
    }

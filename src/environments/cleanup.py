"""
Step 5: Environment Invalidation and Cleanup

Marks environments for deletion and triggers cleanup of expired views, schemas,
and orphaned snapshot tables. Supports both synchronous cleanup and TTL-based
automatic expiration via the janitor process.

Key SQLMesh APIs:
    - Context.invalidate_environment(name, sync=False)
    - cleanup_expired_views(...)
"""

import logging
import typing as t

from sqlmesh.core.context import Context

logger = logging.getLogger(__name__)


def invalidate_environment(
    context: Context,
    environment: str,
    *,
    sync: bool = False,
) -> None:
    """Invalidate an environment, marking it for cleanup.

    Sets the environment's expiration timestamp to the current time,
    marking it for deletion by the janitor process. If sync=True,
    blocks until the environment is fully cleaned up.

    The production environment cannot be invalidated.

    Args:
        context: Initialized SQLMesh Context.
        environment: Name of the environment to invalidate.
        sync: If True, blocks until cleanup is complete.
            If False (default), cleanup happens asynchronously.

    Raises:
        sqlmesh.utils.errors.SQLMeshError: If trying to invalidate production.

    Example:
        >>> ctx = Context(paths="path/to/project")
        >>> invalidate_environment(ctx, "dev__feature_branch", sync=True)
    """
    logger.info(
        "Invalidating environment '%s' (sync=%s)...",
        environment,
        sync,
    )
    context.invalidate_environment(environment, sync=sync)
    logger.info("Environment '%s' invalidated.", environment)


def cleanup_environments(
    context: Context,
    environments: t.Optional[t.List[str]] = None,
    *,
    sync: bool = True,
) -> t.List[str]:
    """Invalidate and clean up one or more environments.

    If specific environment names are provided, invalidates each one.
    Otherwise, triggers cleanup of all already-expired environments.

    Args:
        context: Initialized SQLMesh Context.
        environments: Optional list of environment names to invalidate.
            If None, only cleans up already-expired environments.
        sync: If True (default), blocks until cleanup completes.

    Returns:
        List of environment names that were invalidated.

    Example:
        >>> ctx = Context(paths="path/to/project")
        >>> cleaned = cleanup_environments(ctx,
        ...     environments=["dev__old_branch", "staging__test"])
        >>> print(f"Cleaned up: {cleaned}")
    """
    invalidated = []

    if environments:
        for env_name in environments:
            try:
                invalidate_environment(context, env_name, sync=sync)
                invalidated.append(env_name)
            except Exception as e:
                logger.error(
                    "Failed to invalidate environment '%s': %s",
                    env_name,
                    e,
                )
    else:
        logger.info("Running cleanup for all expired environments...")
        expired = context.state_sync.get_expired_environments()
        for env in expired:
            logger.info("Found expired environment: '%s'", env.name)
            invalidated.append(env.name)

        if expired:
            context.state_sync.delete_expired_environments()
            logger.info("Deleted %d expired environments.", len(expired))
        else:
            logger.info("No expired environments found.")

    return invalidated

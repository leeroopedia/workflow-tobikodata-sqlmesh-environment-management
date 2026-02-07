"""
Step 3: Cross-Environment Data Comparison

Compares data between environments using SQLMesh's table_diff capability.
Performs row-level comparison of model outputs between source and target
environments, identifying schema differences, added/removed rows, and
value changes.

Key SQLMesh APIs:
    - Context.table_diff(source, target, ...)
"""

import logging
import typing as t

from sqlmesh.core.context import Context
from sqlmesh.core.table_diff import SchemaDiff, RowDiff

logger = logging.getLogger(__name__)


def compare_environments(
    context: Context,
    source: str,
    target: str,
    *,
    select_models: t.Optional[t.Collection[str]] = None,
    on: t.Optional[t.List[str]] = None,
    skip_columns: t.Optional[t.List[str]] = None,
    where: t.Optional[str] = None,
    limit: int = 20,
    show: bool = True,
    show_sample: bool = True,
    decimals: int = 3,
    skip_grain_check: bool = False,
) -> t.List:
    """Compare data between two environments.

    Performs row-level comparison of model outputs between a source and target
    environment. Identifies schema differences (added/removed/modified columns),
    row differences (added/removed/changed rows), and provides statistical
    summaries of the changes.

    Args:
        context: Initialized SQLMesh Context.
        source: Source environment name (e.g., "dev").
        target: Target environment name (e.g., "prod").
        select_models: Optional collection of model names to compare.
            If specified, runs in environment mode comparing virtual views.
        on: Join condition columns for row matching. Uses model grain if omitted.
        skip_columns: Columns to exclude from comparison.
        where: Optional SQL filter condition applied to both sides.
        limit: Maximum sample rows per diff category (default 20).
        show: Whether to display results in the console (default True).
        show_sample: Whether to show sample data rows (default True).
        decimals: Decimal precision for float comparisons (default 3).
        skip_grain_check: Skip validation of grain/join columns.

    Returns:
        List of TableDiff objects, one per compared model.

    Example:
        >>> ctx = Context(paths="path/to/project")
        >>> diffs = compare_environments(ctx, "dev", "prod",
        ...     select_models=["my_model"])
        >>> for diff in diffs:
        ...     schema = diff.schema_diff()
        ...     print(f"Schema changes: {schema.has_changes}")
    """
    logger.info("Comparing environments: '%s' vs '%s'", source, target)

    diffs = context.table_diff(
        source=source,
        target=target,
        on=on,
        skip_columns=skip_columns,
        select_models=select_models,
        where=where,
        limit=limit,
        show=show,
        show_sample=show_sample,
        decimals=decimals,
        skip_grain_check=skip_grain_check,
    )

    logger.info("Comparison complete: %d model(s) compared.", len(diffs))
    return diffs


def summarize_comparison(diffs: t.List) -> t.List[t.Dict[str, t.Any]]:
    """Generate a structured summary of comparison results.

    Extracts key metrics from each TableDiff into a dictionary suitable
    for reporting or serialization.

    Args:
        diffs: List of TableDiff objects from compare_environments.

    Returns:
        List of summary dictionaries with comparison statistics.
    """
    summaries = []
    for diff in diffs:
        try:
            schema_diff = diff.schema_diff()
            row_diff = diff.row_diff()
            summary = {
                "source": str(diff.source),
                "target": str(diff.target),
                "schema_changes": schema_diff.has_changes,
                "columns_added": len(schema_diff.added),
                "columns_removed": len(schema_diff.removed),
                "columns_modified": len(schema_diff.modified),
                "source_row_count": row_diff.source_count,
                "target_row_count": row_diff.target_count,
                "full_match_pct": row_diff.full_match_pct,
                "source_only_count": row_diff.s_only_count,
                "target_only_count": row_diff.t_only_count,
            }
        except Exception as e:
            logger.warning("Could not summarize diff for %s: %s", diff.source, e)
            summary = {
                "source": str(diff.source),
                "target": str(diff.target),
                "error": str(e),
            }
        summaries.append(summary)

    return summaries

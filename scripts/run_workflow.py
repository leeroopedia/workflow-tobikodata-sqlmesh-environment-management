#!/usr/bin/env python3
"""
SQLMesh Environment Management - Full Workflow Runner

Executes the complete environment management lifecycle:
  1. Create a development environment
  2. List and inspect environments
  3. Compare development vs production data
  4. Promote validated changes to production
  5. Clean up the development environment

Usage:
    python scripts/run_workflow.py --project ./my_project --env dev
    python scripts/run_workflow.py --project ./my_project --env staging --skip-cleanup
    python scripts/run_workflow.py --help
"""

import argparse
import logging
import sys
import typing as t
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlmesh.core.context import Context

from src.environments.create import create_environment
from src.environments.inspect import list_environments, get_environment_details
from src.environments.compare import compare_environments, summarize_comparison
from src.environments.promote import promote_to_production
from src.environments.cleanup import invalidate_environment
from src.utils.display import (
    display_environment_list,
    display_environment_details,
    display_comparison_summary,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def run_workflow(
    project_path: str,
    environment: str,
    gateway: t.Optional[str] = None,
    skip_comparison: bool = False,
    skip_promotion: bool = False,
    skip_cleanup: bool = False,
    auto_apply: bool = False,
) -> None:
    """Execute the full environment management workflow.

    Args:
        project_path: Path to the SQLMesh project.
        environment: Name of the development environment to manage.
        gateway: Optional gateway name.
        skip_comparison: Skip the data comparison step.
        skip_promotion: Skip the production promotion step.
        skip_cleanup: Skip the cleanup step.
        auto_apply: Automatically apply plans without prompts.
    """
    logger.info("=" * 60)
    logger.info("SQLMesh Environment Management Workflow")
    logger.info("=" * 60)

    kwargs = {"paths": project_path}
    if gateway:
        kwargs["gateway"] = gateway
    context = Context(**kwargs)

    # Step 1: Create Environment
    logger.info("")
    logger.info("Step 1: Creating environment '%s'...", environment)
    logger.info("-" * 40)
    plan = create_environment(
        context,
        environment,
        no_prompts=True,
        auto_apply=auto_apply,
    )
    if not auto_apply:
        context.apply(plan)

    # Step 2: List and Inspect
    logger.info("")
    logger.info("Step 2: Listing and inspecting environments...")
    logger.info("-" * 40)
    summaries = list_environments(context)
    display_environment_list(summaries)

    details = get_environment_details(context, environment)
    display_environment_details(details)

    # Step 3: Compare Environments
    if not skip_comparison:
        logger.info("")
        logger.info("Step 3: Comparing '%s' vs 'prod'...", environment)
        logger.info("-" * 40)
        diffs = compare_environments(
            context,
            source=environment,
            target="prod",
            show=True,
            show_sample=True,
        )
        comparison_summaries = summarize_comparison(diffs)
        display_comparison_summary(comparison_summaries)
    else:
        logger.info("Step 3: Skipping comparison.")

    # Step 4: Promote to Production
    if not skip_promotion:
        logger.info("")
        logger.info("Step 4: Promoting to production...")
        logger.info("-" * 40)
        prod_plan = promote_to_production(
            context,
            no_prompts=True,
            auto_apply=auto_apply,
        )
        if not auto_apply:
            context.apply(prod_plan)
        logger.info("Production promotion complete.")
    else:
        logger.info("Step 4: Skipping promotion.")

    # Step 5: Cleanup
    if not skip_cleanup:
        logger.info("")
        logger.info("Step 5: Cleaning up environment '%s'...", environment)
        logger.info("-" * 40)
        invalidate_environment(context, environment, sync=True)
        logger.info("Cleanup complete.")
    else:
        logger.info("Step 5: Skipping cleanup.")

    logger.info("")
    logger.info("=" * 60)
    logger.info("Workflow complete.")
    logger.info("=" * 60)


def main() -> None:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Run the full SQLMesh environment management workflow.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--project", "-p", default=".", help="SQLMesh project path"
    )
    parser.add_argument(
        "--env", "-e", default="dev", help="Environment name (default: dev)"
    )
    parser.add_argument("--gateway", "-g", default=None, help="Gateway name")
    parser.add_argument("--skip-comparison", action="store_true")
    parser.add_argument("--skip-promotion", action="store_true")
    parser.add_argument("--skip-cleanup", action="store_true")
    parser.add_argument("--auto-apply", action="store_true")

    args = parser.parse_args()

    run_workflow(
        project_path=args.project,
        environment=args.env,
        gateway=args.gateway,
        skip_comparison=args.skip_comparison,
        skip_promotion=args.skip_promotion,
        skip_cleanup=args.skip_cleanup,
        auto_apply=args.auto_apply,
    )


if __name__ == "__main__":
    main()

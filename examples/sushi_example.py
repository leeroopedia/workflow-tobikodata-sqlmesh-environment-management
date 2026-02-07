#!/usr/bin/env python3
"""
Example: Environment Management with the Sushi Demo Project

Demonstrates the environment management workflow using SQLMesh's built-in
sushi example project. This example creates a development environment,
lists environments, and performs cleanup.

Prerequisites:
    - SQLMesh installed: pip install sqlmesh
    - Sushi example project available (comes with SQLMesh)

Usage:
    python examples/sushi_example.py
"""

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlmesh.core.context import Context

from src.environments.create import create_environment
from src.environments.inspect import list_environments, get_environment_details
from src.environments.cleanup import invalidate_environment
from src.utils.display import display_environment_list, display_environment_details

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    """Run the sushi example environment workflow."""
    # The sushi example is bundled with SQLMesh
    # Adjust path to your sushi project location
    sushi_path = Path(__file__).resolve().parent.parent.parent / "examples" / "sushi"

    if not sushi_path.exists():
        logger.error(
            "Sushi example not found at %s. "
            "Please set the path to your SQLMesh sushi example project.",
            sushi_path,
        )
        sys.exit(1)

    logger.info("Using sushi project at: %s", sushi_path)

    # Initialize context
    context = Context(paths=str(sushi_path))

    # Step 1: Create a development environment
    logger.info("\n--- Creating development environment ---")
    plan = create_environment(
        context,
        "dev__sushi_test",
        no_prompts=True,
        skip_backfill=True,
    )
    context.apply(plan)

    # Step 2: List all environments
    logger.info("\n--- Listing environments ---")
    summaries = list_environments(context)
    display_environment_list(summaries)

    # Step 3: Inspect the new environment
    logger.info("\n--- Inspecting dev__sushi_test ---")
    details = get_environment_details(context, "dev__sushi_test")
    display_environment_details(details)

    # Step 4: Clean up
    logger.info("\n--- Cleaning up ---")
    invalidate_environment(context, "dev__sushi_test", sync=True)
    logger.info("Done!")


if __name__ == "__main__":
    main()

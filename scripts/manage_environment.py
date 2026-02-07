#!/usr/bin/env python3
"""
SQLMesh Environment Management CLI

A command-line interface for managing SQLMesh virtual data environments.
Supports creation, inspection, comparison, promotion, and cleanup of
environments through a unified interface.

Usage:
    python scripts/manage_environment.py create --name dev --project ./my_project
    python scripts/manage_environment.py list --project ./my_project
    python scripts/manage_environment.py inspect --name dev --project ./my_project
    python scripts/manage_environment.py compare --source dev --target prod --project ./my_project
    python scripts/manage_environment.py promote --project ./my_project
    python scripts/manage_environment.py cleanup --name dev --project ./my_project
    python scripts/manage_environment.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlmesh.core.context import Context

from config.settings import WorkflowConfig
from src.environments.create import create_environment
from src.environments.inspect import list_environments, get_environment_details
from src.environments.compare import compare_environments, summarize_comparison
from src.environments.promote import promote_to_production
from src.environments.cleanup import invalidate_environment, cleanup_environments
from src.utils.display import (
    display_environment_list,
    display_environment_details,
    display_comparison_summary,
)
from src.utils.validation import (
    validate_environment_name,
    validate_not_production,
    validate_date,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def _build_context(args: argparse.Namespace) -> Context:
    """Build a SQLMesh Context from CLI arguments."""
    kwargs = {"paths": args.project}
    if args.gateway:
        kwargs["gateway"] = args.gateway
    return Context(**kwargs)


def cmd_create(args: argparse.Namespace) -> None:
    """Handle the 'create' subcommand."""
    name = validate_environment_name(args.name)
    validate_date(args.start)
    validate_date(args.end)

    context = _build_context(args)
    plan = create_environment(
        context,
        name,
        create_from=args.create_from,
        start=args.start,
        end=args.end,
        skip_tests=args.skip_tests,
        skip_backfill=args.skip_backfill,
        no_prompts=args.no_prompts,
        auto_apply=args.auto_apply,
    )

    if args.auto_apply:
        logger.info("Plan auto-applied for environment '%s'.", name)
    elif args.apply:
        context.apply(plan)
        logger.info("Environment '%s' created and applied.", name)
    else:
        logger.info(
            "Plan created for '%s'. Use --apply or --auto-apply to apply.", name
        )


def cmd_list(args: argparse.Namespace) -> None:
    """Handle the 'list' subcommand."""
    context = _build_context(args)
    summaries = list_environments(context)
    display_environment_list(summaries)


def cmd_inspect(args: argparse.Namespace) -> None:
    """Handle the 'inspect' subcommand."""
    name = validate_environment_name(args.name)
    context = _build_context(args)
    details = get_environment_details(context, name)
    display_environment_details(details)


def cmd_compare(args: argparse.Namespace) -> None:
    """Handle the 'compare' subcommand."""
    context = _build_context(args)

    models = args.models.split(",") if args.models else None
    on = args.on.split(",") if args.on else None

    diffs = compare_environments(
        context,
        args.source,
        args.target,
        select_models=models,
        on=on,
        limit=args.limit,
        show=not args.quiet,
        show_sample=not args.no_sample,
        decimals=args.decimals,
    )

    if args.summary:
        summaries = summarize_comparison(diffs)
        display_comparison_summary(summaries)


def cmd_promote(args: argparse.Namespace) -> None:
    """Handle the 'promote' subcommand."""
    validate_date(args.start)
    validate_date(args.end)

    context = _build_context(args)
    plan = promote_to_production(
        context,
        start=args.start,
        end=args.end,
        no_gaps=not args.allow_gaps,
        skip_tests=args.skip_tests,
        no_prompts=args.no_prompts,
        auto_apply=args.auto_apply,
    )

    if args.auto_apply:
        logger.info("Production plan auto-applied.")
    elif args.apply:
        context.apply(plan)
        logger.info("Production promotion applied.")
    else:
        logger.info("Production plan created. Use --apply or --auto-apply to apply.")


def cmd_cleanup(args: argparse.Namespace) -> None:
    """Handle the 'cleanup' subcommand."""
    context = _build_context(args)

    if args.name:
        names = [validate_not_production(n) for n in args.name]
        cleaned = cleanup_environments(
            context, environments=names, sync=args.sync
        )
    else:
        cleaned = cleanup_environments(context, sync=args.sync)

    if cleaned:
        logger.info("Cleaned up environments: %s", ", ".join(cleaned))
    else:
        logger.info("No environments were cleaned up.")


def main() -> None:
    """Main entry point for the environment management CLI."""
    parser = argparse.ArgumentParser(
        description="SQLMesh Environment Management CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--project", "-p",
        default=".",
        help="Path to the SQLMesh project (default: current directory)",
    )
    parser.add_argument(
        "--gateway", "-g",
        default=None,
        help="Gateway name for multi-warehouse configurations",
    )
    parser.add_argument(
        "--config", "-c",
        default=None,
        help="Path to workflow configuration YAML file",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # --- create ---
    create_parser = subparsers.add_parser("create", help="Create a new environment")
    create_parser.add_argument("--name", "-n", required=True, help="Environment name")
    create_parser.add_argument(
        "--create-from", default=None, help="Base environment (default: prod)"
    )
    create_parser.add_argument("--start", default=None, help="Backfill start date")
    create_parser.add_argument("--end", default=None, help="Backfill end date")
    create_parser.add_argument("--skip-tests", action="store_true")
    create_parser.add_argument("--skip-backfill", action="store_true")
    create_parser.add_argument("--no-prompts", action="store_true")
    create_parser.add_argument("--auto-apply", action="store_true")
    create_parser.add_argument(
        "--apply", action="store_true", help="Apply the plan after creation"
    )
    create_parser.set_defaults(func=cmd_create)

    # --- list ---
    list_parser = subparsers.add_parser("list", help="List all environments")
    list_parser.set_defaults(func=cmd_list)

    # --- inspect ---
    inspect_parser = subparsers.add_parser(
        "inspect", help="Inspect an environment"
    )
    inspect_parser.add_argument("--name", "-n", required=True, help="Environment name")
    inspect_parser.set_defaults(func=cmd_inspect)

    # --- compare ---
    compare_parser = subparsers.add_parser(
        "compare", help="Compare two environments"
    )
    compare_parser.add_argument(
        "--source", "-s", required=True, help="Source environment"
    )
    compare_parser.add_argument(
        "--target", "-t", required=True, help="Target environment"
    )
    compare_parser.add_argument(
        "--models", "-m", default=None,
        help="Comma-separated model names to compare",
    )
    compare_parser.add_argument(
        "--on", default=None, help="Comma-separated join columns"
    )
    compare_parser.add_argument("--limit", type=int, default=20)
    compare_parser.add_argument("--decimals", type=int, default=3)
    compare_parser.add_argument("--quiet", "-q", action="store_true")
    compare_parser.add_argument("--no-sample", action="store_true")
    compare_parser.add_argument(
        "--summary", action="store_true",
        help="Show summary table of comparison results",
    )
    compare_parser.set_defaults(func=cmd_compare)

    # --- promote ---
    promote_parser = subparsers.add_parser(
        "promote", help="Promote changes to production"
    )
    promote_parser.add_argument("--start", default=None)
    promote_parser.add_argument("--end", default=None)
    promote_parser.add_argument("--allow-gaps", action="store_true")
    promote_parser.add_argument("--skip-tests", action="store_true")
    promote_parser.add_argument("--no-prompts", action="store_true")
    promote_parser.add_argument("--auto-apply", action="store_true")
    promote_parser.add_argument("--apply", action="store_true")
    promote_parser.set_defaults(func=cmd_promote)

    # --- cleanup ---
    cleanup_parser = subparsers.add_parser(
        "cleanup", help="Invalidate and clean up environments"
    )
    cleanup_parser.add_argument(
        "--name", "-n", nargs="*", default=None,
        help="Environment name(s) to invalidate",
    )
    cleanup_parser.add_argument(
        "--sync", action="store_true",
        help="Block until cleanup completes",
    )
    cleanup_parser.set_defaults(func=cmd_cleanup)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()

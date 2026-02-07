"""
Display helpers for formatting environment information.

Provides formatted output for environment listings, comparisons,
and status reports using rich console output.
"""

import typing as t

from rich.console import Console
from rich.table import Table


console = Console()


def display_environment_list(summaries: t.List) -> None:
    """Display a formatted table of environments.

    Args:
        summaries: List of EnvironmentSummary objects.
    """
    table = Table(title="SQLMesh Environments")
    table.add_column("Name", style="cyan", no_wrap=True)
    table.add_column("Plan ID", style="dim")
    table.add_column("Finalized", style="green")
    table.add_column("Expired", style="red")
    table.add_column("Expiration", style="yellow")

    for env in summaries:
        table.add_row(
            env.name,
            env.plan_id or "-",
            "Yes" if env.finalized_ts else "No",
            "Yes" if env.expired else "No",
            str(env.expiration_ts) if env.expiration_ts else "-",
        )

    console.print(table)


def display_environment_details(details: t.Dict[str, t.Any]) -> None:
    """Display detailed information about a single environment.

    Args:
        details: Dictionary from get_environment_details().
    """
    if not details.get("exists"):
        console.print(f"[red]Environment '{details['name']}' not found.[/red]")
        return

    table = Table(title=f"Environment: {details['name']}")
    table.add_column("Property", style="cyan")
    table.add_column("Value")

    for key, value in details.items():
        if key in ("name", "exists"):
            continue
        table.add_row(key.replace("_", " ").title(), str(value))

    console.print(table)


def display_comparison_summary(summaries: t.List[t.Dict[str, t.Any]]) -> None:
    """Display a summary table of comparison results.

    Args:
        summaries: List of summary dicts from summarize_comparison().
    """
    table = Table(title="Environment Comparison Results")
    table.add_column("Model", style="cyan")
    table.add_column("Schema Changes", style="yellow")
    table.add_column("Source Rows", justify="right")
    table.add_column("Target Rows", justify="right")
    table.add_column("Match %", justify="right", style="green")
    table.add_column("Source Only", justify="right", style="red")
    table.add_column("Target Only", justify="right", style="blue")

    for s in summaries:
        if "error" in s:
            table.add_row(s["source"], f"[red]Error: {s['error']}[/red]", *["-"] * 5)
            continue

        table.add_row(
            s["source"],
            "Yes" if s["schema_changes"] else "No",
            str(s.get("source_row_count", "-")),
            str(s.get("target_row_count", "-")),
            f"{s.get('full_match_pct', 0):.1f}%",
            str(s.get("source_only_count", "-")),
            str(s.get("target_only_count", "-")),
        )

    console.print(table)
